"""Round 207 (1.1.12b45): the user's pastry-shop test (13.12). The draft stays with its chat through Settings and chat
switches; fewer cards in code mode (a plain git push or an unknown command asks once per chat, a forced push every time);
PowerShell 5.1 gets `&&` it understands; an answer that only promises work does it now; code and deep thinking check
their own work once; screenshots, QR codes and files show up in the chat; a code chat waits a minute for a strong model
instead of handing the code to a weak one; DeepSeek; no answer chips for a quiz question."""
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from lanterna import chat, coder, discovery, qr, sources
from lanterna.chat import Conversation, Redo
from lanterna.discovery import Candidate
from lanterna.providers import PROVIDERS, Client, ToolCall, ToolCalls, depth_params
from lanterna.router import Router, Waiting

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "lanterna"
JS = (SRC / "ui" / "app.js").read_text(encoding="utf-8")


@pytest.fixture(autouse=True)
def own_home(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    monkeypatch.setattr(discovery.keys, "get_key", lambda pid: None)


# ---------------------------------------------------------------- 1. the draft
def test_the_draft_belongs_to_its_chat_and_survives_settings():
    assert 'localStorage.getItem("drafts")' in JS and 'const draftKey = () => thread ? String(thread) : privateNext ? "-new" : "new";' in JS
    body = JS[JS.index("function saveDraft()"):JS.index("function putDraft()")]
    assert 'startsWith("-")' in body                       # a private chat's draft is never kept on disk
    open_ = JS[JS.index("async function openThread"):]
    assert "putDraft();" in open_[:open_.index("\n}\n")]
    assert "if (newKey) delete drafts[newKey]; saveDraft();" in JS     # a sent message isn't a draft any more
    # closing Settings redraws the box: it gets the draft back before anything can save an empty box over it
    main = JS[JS.index("function renderMain()"):]
    assert main.index('inp.value = drafts[draftKey()] || "";') < main.index("const fit = () =>")


# ---------------------------------------------------------------- 3. fewer cards
def test_powershell_51_gets_and_and_it_understands():
    assert coder.ps51('cd "x y" && git init && git add .') == 'cd "x y"; if ($?) { git init; if ($?) { git add . } }'
    assert coder.ps51('echo "a && b"') == 'echo "a && b"'
    assert coder.ps51("a || b && c") == "a || b && c"
    assert coder.ps51("npm test") == "npm test"


@pytest.mark.parametrize("cmd,key", [
    ("git push", "push:origin"), ("git push -u origin main", "push:origin"), ("git push origin HEAD", "push:origin"),
    ("git push --force", ""), ("git push origin +main", ""), ("git push -f origin main", ""),
    ("npm publish", ""), ("git push origin main; git push backup main", ""),
])
def test_a_plain_push_has_a_key_a_forced_one_none(cmd, key):
    assert coder.push_key(cmd) == key


def test_a_forced_push_always_asks_with_its_own_reason():
    j = coder.judge("git push -u origin main --force", "windows")
    assert "publish" in j["always"] and "force" in j["always"]
    assert "force" not in coder.ONCE
    assert 'force: "It overwrites what is already on the server (a forced push), so it asks every time."' in JS
    assert "Lanterna doesn't know this command well, so it asks once in this chat." in JS


def _coder(tmp_path, mode="semi", answers=None):
    asked = []

    def ask(kind, d):
        asked.append(d)
        return (answers or {}).get(len(asked), "allow")
    c = coder.Coder(root=lambda: tmp_path, ask=ask, mode=lambda: mode, tid=lambda: 7, turn=lambda: "t",
                    emit=lambda e: None, home=tmp_path / "home")
    return c, asked


def test_a_plain_push_asks_once_per_chat_a_forced_push_every_time(tmp_path, monkeypatch):
    c, asked = _coder(tmp_path)
    run = lambda cmd: c._may_run(cmd, coder.judge(cmd, "windows"), False)   # noqa: E731
    for cmd in ("git push -u origin main", "git push", "git push origin main"):
        run(cmd)
    assert len(asked) == 1 and asked[0]["goes_on"]
    run("git push --force origin main")
    run("git push --force origin main")
    assert len(asked) == 3 and "force" in asked[-1]["why"] and not asked[-1]["goes_on"]


def test_in_ask_mode_every_push_still_asks(tmp_path):
    c, asked = _coder(tmp_path, mode="ask")
    c._may_run("git push", coder.judge("git push", "windows"), False)
    c._may_run("git push", coder.judge("git push", "windows"), False)
    assert len(asked) == 2


def test_the_coder_writes_in_the_chats_folder_not_in_lanterna_projects():
    src = (SRC / "app.py").read_text(encoding="utf-8")
    assert 'x.name.startswith("project_") and self._code_on()' in src


def test_the_guide_asks_for_real_work_and_real_facts():
    g = coder.guide(Path("C:/p"))
    for words in ("chat_show", "code_screenshot", "chat_qr", "never invent", "force-push"):
        assert words in g, words


# ---------------------------------------------------------------- 4. honesty
@pytest.mark.parametrize("text", [
    "Дай мені трохи часу, я зараз перепишу весь код і зроблю так, щоб ти відкрив сайт. Повертаюся з результатом!",
    "Напиши **«продовжуй»**, і я одразу переходжу до налаштування проекту!",
    "Приступаю до роботи зараз.",
    "Ok, give me a moment and I'll get back with the results.",
    "Dammi un momento e torno con il sito pronto.",
])
def test_a_promise_of_work_is_caught(text):
    assert chat.promise_phrase(text)


@pytest.mark.parametrize("text", [
    "Готово. Сайт працює, перевір за посиланням.", "Ecco fatto: il sito è pronto.",
    "Зараз я все переробив: ось що змінилось.", "Here is the plan: first the menu, then the map.",
])
def test_a_report_of_work_is_not_a_promise(text):
    assert not chat.promise_phrase(text)


def _conv(script, names=("code_write",), depth="", code=False):
    """A conversation whose model says what `script` gives, round by round (a ToolCall tuple or text)."""
    ran, rounds = [], []

    class R:
        current = SimpleNamespace(label="test", provider="gemini")

        def lacks_tools(self):
            return False

        def begin_answer(self):
            pass

        def stream(self, msgs, **kw):
            rounds.append([dict(m) for m in msgs])
            step = script[len(rounds) - 1] if len(rounds) - 1 < len(script) else "Done."
            if isinstance(step, tuple):
                yield ToolCalls([ToolCall(f"c{len(rounds)}", *step)])
            else:
                yield step

    box = SimpleNamespace(tools={n: SimpleNamespace(label="🛠") for n in names}, store=SimpleNamespace(facts=lambda: []),
                          schemas=lambda ctx: [{"type": "function", "function": {"name": n}} for n in names],
                          run=lambda n, a: ran.append(n) or "Saved")
    c = Conversation(router=R(), toolbox=box)
    c.depth = depth
    if code:
        c.code_note = "code mode"
    return c, ran, rounds


def test_an_answer_that_only_promises_does_the_work_now():
    conv, ran, rounds = _conv(["Дай мені трохи часу, повертаюся з результатом!",
                               ("code_write", '{"path": "index.html"}'), "Готово: index.html записано."])
    out = list(conv.ask("зроби сайт"))
    redo = [p for p in out if isinstance(p, Redo)]
    assert len(redo) == 1 and redo[0].promise and "часу" in redo[0].said
    assert ran == ["code_write"]
    assert "nothing runs after your reply ends" in rounds[1][-1]["content"]
    assert conv.last_reply.startswith("Готово")


def test_a_second_promise_is_not_chased_again():
    conv, _, rounds = _conv(["Give me a moment.", "Give me a moment, I'll get back with it."])
    list(conv.ask("make it"))
    assert len(rounds) == 2


def test_code_work_is_checked_once_before_the_answer():
    conv, ran, rounds = _conv([("code_write", '{"path": "a"}'), ("code_write", '{"path": "b"}'), "Fatto.",
                               ("code_write", '{"path": "a"}'), "Fatto e controllato."], code=True)
    out = list(conv.ask("fai il sito"))
    assert [p.review for p in out if isinstance(p, Redo)] == [True]
    assert any("check your own work" in (m.get("content") or "") for m in rounds[3])
    assert conv.last_reply == "Fatto e controllato."


def test_a_plain_chat_or_one_change_is_not_checked_again():
    conv, _, _ = _conv([("code_write", '{"path": "a"}'), ("code_write", '{"path": "b"}'), "Done."])
    assert not any(isinstance(p, Redo) for p in conv.ask("x"))
    conv, _, _ = _conv([("code_write", '{"path": "a"}'), "Done."], depth="deep")
    assert not any(isinstance(p, Redo) for p in conv.ask("x"))


def test_the_rules_forbid_invented_facts():
    assert 'like \\"since 1988\\"' in (SRC / "chat.py").read_text(encoding="utf-8")
    assert "never fill a gap from" in chat.HONEST_GUIDE


def test_the_window_says_why_it_answers_again():
    src = (SRC / "app.py").read_text(encoding="utf-8")
    assert 't("Lanterna checks the work once more before the answer"' in src
    assert 't("The answer only promised the work («{said}»): Lanterna asked the model to do it now"' in src


# ---------------------------------------------------------------- 5. files, screenshots and QR codes in the chat
def test_a_qr_code_is_a_picture():
    s = qr.svg("https://example.org/a")
    assert s.startswith("<svg") and 'fill="#fff"' in s and s.count("h1v1h-1z") > 100


def test_shown_files_are_kept_with_the_answer():
    raw = json.dumps({"shown": [{"path": "C:/x/shots/a.png", "size": 5, "caption": "390×844"},
                                {"path": "C:/p/site/index.html", "rel": "site/index.html", "auto": True},
                                {"path": "bad\nname"}, "junk"]})
    v = sources.view(raw)["shown"]
    assert v[0] == {"path": "C:/x/shots/a.png", "label": "a.png", "image": True, "caption": "390×844", "size": 5}
    assert v[1]["label"] == "site/index.html" and not v[1]["image"] and len(v) == 2


def test_the_window_draws_pictures_through_lanterna_only():
    assert "function shownBox(src)" in JS and "api.shown_file(img.dataset.shown)" in JS
    gui = (SRC / "gui.py").read_text(encoding="utf-8")
    assert '"shown_file", "open_shown", "show_shown"' in gui
    src = (SRC / "app.py").read_text(encoding="utf-8")
    body = src[src.index("    def _shown(self, path: str)"):]
    assert "self.store.shown_somewhere(raw)" in body[:900]


def test_only_a_file_an_answer_showed_can_be_opened(tmp_path):
    from lanterna.store import Store
    st = Store(tmp_path / "s.db")
    tid = st.new_thread("x")
    f = tmp_path / "shot.png"
    f.write_bytes(b"\x89PNG....")
    st.add(tid, "assistant", "here", sources=json.dumps({"shown": [{"path": str(f)}]}))
    assert st.shown_somewhere(str(f))
    assert not st.shown_somewhere(str(tmp_path / "other.png"))
    assert not st.shown_somewhere(str(f)[:-1])


def test_a_web_picture_in_markdown_is_a_marked_link():
    assert '(pic ? "🖼 " : "") + label' in JS


def test_done_cards_go_above_the_answer():
    assert "box.before(acts)" in JS


def test_screenshots_stay_on_this_computer_and_public_pages(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / "index.html").write_text("<p>x</p>", encoding="utf-8")
    assert c._shot_target("index.html").startswith("file:")
    assert c._shot_target("http://0.0.0.0:5173/") == "http://localhost:5173/"
    for bad in ("http://192.168.1.5/", "../x.html", "missing.html"):
        with pytest.raises(coder.CodeError):
            c._shot_target(bad)


def test_a_screenshot_never_uses_the_users_browser_profile():
    src = (SRC / "coder.py").read_text(encoding="utf-8")
    body = src[src.index("    def screenshot("):src.index("    def share(")]
    assert 'tempfile.mkdtemp(prefix="lanterna-shot-")' in body and "--user-data-dir={prof}" in body
    assert "shutil.rmtree(prof, ignore_errors=True)" in body


def test_sharing_asks_every_time(tmp_path, monkeypatch):
    import socket
    c, asked = _coder(tmp_path, answers={1: "deny"})
    monkeypatch.setattr(socket, "create_connection", lambda *a, **k: SimpleNamespace(close=lambda: None))
    from lanterna import phoneapp
    monkeypatch.setattr(phoneapp, "find_cloudflared", lambda: "C:/cf/cloudflared.exe")
    with pytest.raises(coder.CodeError, match="said no"):
        c.share(5173)
    assert asked[0]["why"] == ["share"]


def test_pictures_from_any_tool_reach_the_model():
    src = (SRC / "chat.py").read_text(encoding="utf-8")
    assert "pics = browser.take_images()            # Chrome's screenshots, or the coder's" in src


# ---------------------------------------------------------------- 6. models
def _router(*cands):
    return Router(list(cands), client_for=lambda pid: None)


def test_a_code_chat_waits_for_a_strong_model_instead_of_a_weak_one():
    strong, weak = Candidate("gemini", "gemini-3.5-flash", 88), Candidate("gemini", "gemini-3.5-flash-lite", 76)
    r = _router(strong, weak)
    now = r._clock()
    r._until[("gemini", "gemini-3.5-flash")] = now + 40
    r._why[("gemini", "gemini-3.5-flash")] = "rate"
    r.begin_answer()
    assert r._strong_back(r.available(), False) == (strong, pytest.approx(40, abs=1))
    assert r._strong_back(r.available(), False) is not None
    assert r._strong_back(r.available(), False) is None          # twice per answer at most
    r.begin_answer()
    r._until[("gemini", "gemini-3.5-flash")] = now + 600          # a long rest: not worth the wait
    assert r._strong_back(r.available(), False) is None


def test_no_wait_when_a_strong_model_is_free():
    r = _router(Candidate("gemini", "a", 88), Candidate("groq", "b", 87), Candidate("gemini", "lite", 76))
    r._until[("gemini", "a")] = r._clock() + 30
    r._why[("gemini", "a")] = "rate"
    assert r._strong_back(r.available(), False) is None


def test_code_weak_marks_lite_and_small_models():
    r = _router(Candidate("gemini", "flash", 88), Candidate("gemini", "lite", 76), Candidate("x", "gemma", 80),
                Candidate("y", "good", 86))
    assert [c.model for c in r.candidates if r.code_weak(c)] == ["lite", "gemma"]


def test_deepseek_is_a_service_and_its_thinking_goes_back():
    p = PROVIDERS["deepseek"]
    assert p.base_url == "https://api.deepseek.com" and "Paid" in p.note
    assert depth_params("deepseek", "deepseek-v4-pro", "quick") == ({"thinking": {"type": "disabled"}}, {})
    sent = []

    def h(req):
        sent.append(json.loads(req.content))
        body = ("data: " + json.dumps({"choices": [{"delta": {"reasoning_content": "Let me write it."}}]}) + "\n\n"
                + "data: " + json.dumps({"choices": [{"delta": {"tool_calls": [{"index": 0, "id": "t1", "function": {
                    "name": "code_write", "arguments": "{}"}}]}, "finish_reason": "tool_calls"}]}) + "\n\n")
        return httpx.Response(200, content=body.encode(), headers={"content-type": "text/event-stream"})
    out = list(Client(p, "k", transport=httpx.MockTransport(h)).stream_chat("deepseek-v4-pro", [
        {"role": "user", "content": "hi"}]))
    calls = [x for x in out if isinstance(x, ToolCalls)][0]
    assert calls.reasoning == "Let me write it."


def test_another_service_never_gets_deepseeks_reasoning():
    sent = []

    def h(req):
        sent.append(json.loads(req.content))
        return httpx.Response(200, content=b'data: {"choices": [{"delta": {"content": "ok"}, "finish_reason": "stop"}]}\n\n',
                              headers={"content-type": "text/event-stream"})
    msgs = [{"role": "assistant", "content": None, "reasoning_content": "secret", "tool_calls": []}]
    list(Client(PROVIDERS["groq"], "k", transport=httpx.MockTransport(h)).stream_chat("m", msgs))
    assert "reasoning_content" not in sent[0]["messages"][0]


def test_deepseek_v4_flash_is_strong_enough_for_code():
    assert discovery.score("deepseek-v4-flash") >= 84


# ---------------------------------------------------------------- 7. quiz questions get no answer chips
@pytest.mark.parametrize("reply,quiz", [
    ("Prova a dirmi: che differenza c'è tra un'interfaccia e una classe astratta (COME vs COSA)?", True),
    ("Seconda domanda: cos'è il bytecode?", True),
    ("Спробуй відповісти: що таке JVM?", True),
    ("Хочеш, я додам форму?", False),
    ("Want me to run the tests too?", False),
])
def test_a_quiz_question_has_no_suggested_answers(reply, quiz):
    assert chat.quiz_question(reply) is quiz


def test_the_model_can_say_none():
    assert chat.clean_follow_ups("NONE") == []


# ---------------------------------------------------------------- what it did stays for the next answers
def test_the_next_answer_knows_what_the_last_one_did():
    acts = chat.acts_of([("code_write", '{"path": "index.html", "content": "' + "x" * 5000 + '"}')], [])
    assert len(acts) == 1 and "index.html" in acts[0] and len(acts[0]) < 400
    assert chat.with_acts("Готово.", acts).startswith("Готово.")
    assert "index.html" in chat.with_acts("Готово.", acts)
    assert chat.with_acts("Готово.", []) == "Готово."
    # the saved answer stays the answer; the list is added only on the way to the model
    sent = chat._dated({"role": "assistant", "content": "Готово.", "acts": acts})
    assert "acts" not in sent and sent["content"].startswith("Готово.\n\n[Lanterna:")


def test_a_fresh_file_still_asks_in_every_mode(tmp_path):
    assert "fresh" not in coder.ONCE
    src = (SRC / "coder.py").read_text(encoding="utf-8")
    assert 'not (mode == "full" and r == "unknown")' in src


def test_new_strings_are_translated():
    from lanterna import i18n
    for en in ("Lanterna checks the work once more before the answer",
               "The answer only promised the work («{said}»): Lanterna asked the model to do it now",
               PROVIDERS["deepseek"].note,
               "It overwrites what is already on the server (a forced push), so it asks every time."):
        for lang in ("uk", "it", "de", "es", "fr", "pl"):
            assert i18n.t(en, lang) != en, (en, lang)
