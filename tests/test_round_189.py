"""Round 189 (1.1.12b25): an answer Gemini broke off half-way (its error comes as plain JSON lines after a 200) is
no longer taken for a whole answer: another model writes it again; a chat's pinned notes win over an old summary;
«I saved it in our memory» with nothing saved is caught; macOS no longer holds up a version."""
import json
from pathlib import Path

import httpx
import pytest

from lanterna import chat, discovery
from lanterna.chat import Conversation, Redo
from lanterna.discovery import Candidate
from lanterna.providers import PROVIDERS, Client, ProviderError
from lanterna.router import Router

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def own_home(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    monkeypatch.setattr(discovery.keys, "get_key", lambda pid: None)


def word(text, end=None):
    return {"choices": [{"delta": {"content": text}, "finish_reason": end}]}


def lines(*chunks) -> str:
    return "".join(f"data: {json.dumps(c, ensure_ascii=False)}\n\n" for c in chunks)


# what Gemini really sent on 08.12 when it was overloaded in the middle of an answer
BUSY = ('[{\n  "error": {\n    "code": 503,\n    "message": "This model is currently experiencing high demand. '
        'Spikes in demand are usually temporary. Please try again later.",\n    "status": "UNAVAILABLE"\n  }\n}\n]\n')


def client(body: str, pid="gemini") -> Client:
    return Client(PROVIDERS[pid], "k", transport=httpx.MockTransport(
        lambda r: httpx.Response(200, content=body.encode(), headers={"content-type": "text/event-stream"})))


# ---------------------------------------------------------------- the stream
def test_an_error_after_half_an_answer_is_an_error():
    c = client(lines(word("Як сьогодні "), word("по само")) + BUSY)
    got = []
    with pytest.raises(ProviderError) as e:
        for p in c.stream_chat("gemini-3.5-flash-lite", [{"role": "user", "content": "hi"}]):
            got.append(p)
    assert "".join(x for x in got if isinstance(x, str)) == "Як сьогодні по само"
    assert e.value.kind == "dropped" and "high demand" in str(e.value)


def test_a_stream_with_odd_lines_and_no_end_is_dropped():
    with pytest.raises(ProviderError) as e:
        list(client(lines(word("Half a sent")) + "<html>502 Bad Gateway</html>\n").stream_chat("m", []))
    assert e.value.kind == "dropped"


def test_a_service_that_never_says_the_end_still_answers():
    # not every service sends [DONE] or a finish_reason: a clean stream without them is a whole answer
    assert "".join(p for p in client(lines(word("Hi"))).stream_chat("m", []) if isinstance(p, str)) == "Hi"


@pytest.mark.parametrize("body", [
    lines(word("Whole."), word("", "stop")),                              # an end, no [DONE]
    lines(word("Whole."), word("", "stop")) + "data: [DONE]\n\n",
    lines(word("Whole.")) + "data: [DONE]\n\n",                           # [DONE], no finish_reason
    ": keep-alive\n\n" + lines(word("Whole."), word("", "stop")) + "event: done\n\n",
])
def test_a_whole_answer_stays_whole(body):
    assert "".join(p for p in client(body).stream_chat("m", []) if isinstance(p, str)) == "Whole."


def test_a_busy_limit_in_plain_lines_is_a_limit():
    body = lines(word("a")) + '[{"error": {"code": 429, "message": "Resource has been exhausted (e.g. check quota)."}}]\n'
    with pytest.raises(ProviderError) as e:
        list(client(body).stream_chat("m", []))
    assert e.value.kind == "rate"


# ---------------------------------------------------------------- another model writes it again
def _conv(answers: dict) -> tuple[Conversation, list[str]]:
    asked = []

    def make(pid):
        def h(req):
            model = json.loads(req.content)["model"]
            asked.append(model)
            return httpx.Response(200, content=answers[model].encode(), headers={"content-type": "text/event-stream"})
        return Client(PROVIDERS[pid], "k", transport=httpx.MockTransport(h))
    r = Router([Candidate("gemini", "lite", 60), Candidate("groq", "llama", 50)], client_for=make)
    return Conversation(r, "Mia"), asked


def test_a_broken_off_answer_is_written_again_by_another_model():
    conv, asked = _conv({"lite": lines(word("Як сьогодні по само")) + BUSY,
                         "llama": lines(word("Як сьогодні по самопочуттю?"), word("", "stop"))})
    out = list(conv.ask("плече трохи боліло"))
    assert asked == ["lite", "llama"]
    assert any(isinstance(p, Redo) and p.cut for p in out)
    after = out[next(i for i, p in enumerate(out) if isinstance(p, Redo)) + 1:]
    assert "".join(p for p in after if isinstance(p, str)) == "Як сьогодні по самопочуттю?"
    assert conv.last_reply == "Як сьогодні по самопочуттю?"


def test_when_no_other_model_can_the_first_words_come_back_with_the_error():
    conv, asked = _conv({"lite": lines(word("Як сьогодні по само")) + BUSY,
                         "llama": lines(word("Ще"))})                     # breaks off too, before a whole word... then
    conv.router.candidates = conv.router.candidates[:1]                   # only one model to ask
    out = []
    with pytest.raises(ProviderError):
        for p in conv.ask("плече"):
            out.append(p)
    after = out[next(i for i, p in enumerate(out) if isinstance(p, Redo)) + 1:]
    assert "".join(p for p in after if isinstance(p, str)) == "Як сьогодні по само"


def test_the_window_says_why_it_starts_again():
    src = (ROOT / "src" / "lanterna" / "app.py").read_text(encoding="utf-8")
    assert 't("The model stopped in the middle of the answer (its service was busy): another model writes it again"' in src


# ---------------------------------------------------------------- notes win over an old summary
def test_the_notes_are_the_state_now_and_never_asked_again():
    note = chat.pins_note({"notes": "Поточний стан: 5-й тиждень 6-тижневого циклу.", "files": []}, "gemini")
    assert "the state of things NOW, newer than any summary above" in note
    assert "never ask the user for something it already says" in note
    c = Conversation(Router([]), "Mia")
    c.summary = "- Міки на 4-му тижні циклу.\n- Асистент просить Міки повідомити, на якому тижні він зараз."
    s = c._summary_note()
    assert "they are right, and a question in it may have been answered since" in s and "4-му тижні" in s


def test_the_summary_is_written_to_agree_with_the_notes():
    seen = []
    chat.summarize(lambda msgs: seen.append(msgs) or "ok", "old", [{"role": "user", "content": "hi", "at": 0}],
                   notes="5-й тиждень")
    body = seen[0][1]["content"]
    assert body.startswith("The chat's pinned notes (true now):\n5-й тиждень\n\nSummary so far:\nold")
    assert "A question that was answered later is not open any more" in chat.SUMMARY_PROMPT
    assert "summarize(router.quick, old, msgs[upto:new_upto], notes)" in (ROOT / "src" / "lanterna" / "app.py").read_text(encoding="utf-8")


# ---------------------------------------------------------------- «I saved it in our memory»
@pytest.mark.parametrize("text", [
    "Зафіксував цей момент у нашій пам'яті: на метелику слідкуємо за плечем.",
    "Запам’ятав у пам’яті чату, що плече боліло.",
    "I've saved it to our memory.",
])
def test_saving_to_memory_with_nothing_saved_is_caught(text):
    assert chat.claim_phrase(text, ran=[])
    assert not chat.claim_phrase(text, ran=["chat_notes"]) and not chat.claim_phrase(text, ran=["remember"])


def test_talking_about_memory_is_not_a_claim():
    assert not chat.claim_phrase("Пам'ять м'язів допоможе тобі повернутись.", ran=[])
