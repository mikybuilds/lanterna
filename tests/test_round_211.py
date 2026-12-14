"""Round 211 (1.1.12b52): a strong model that thinks too long to start is asked once more at its usual depth
instead of handing the code to a weaker model, and Gemini's headers get the same wait as its first word."""
import pytest

from lanterna import providers
from lanterna.providers import Client, Provider, ProviderError


def _heavy():
    e = ProviderError("timeout", "The model did not start answering in time")
    e.heavy = True
    return e


def _client(script, pid="gemini"):
    c = Client(Provider(pid, "Test", "http://127.0.0.1:9/v1", needs_key=False), timeout=10)
    calls = []

    def fake(model, messages, temperature, tools, tool_choice, extra=None, gem=None, slow=1.0):
        calls.append({"gem": gem, "extra": extra, "slow": slow})
        step = script[len(calls) - 1]
        if isinstance(step, Exception):
            if step.kind == "timeout" and "started" in str(step):
                yield "half"
            raise step
        yield step

    c._stream = fake
    return c, calls


def _run(c, depth="deep", model="gemini-3.7-flash"):
    return "".join(p for p in c.stream_chat(model, [{"role": "user", "content": "x" * 60_000}], depth=depth)
                   if isinstance(p, str))


def test_a_deep_thinker_that_never_started_is_asked_again_at_its_usual_depth():
    c, calls = _client([_heavy(), "done"])
    assert _run(c) == "done"
    assert calls[0]["gem"] == {"thinking_level": "high"}
    assert calls[1]["gem"] is None and calls[1]["extra"] is None
    assert calls[1]["slow"] >= 1.5
    c.close()


def test_only_once():
    c, calls = _client([_heavy(), _heavy()])
    with pytest.raises(ProviderError):
        _run(c)
    assert len(calls) == 2
    c.close()


def test_a_usual_depth_timeout_is_not_asked_again():
    c, calls = _client([_heavy()])
    with pytest.raises(ProviderError):
        _run(c, depth="")
    assert len(calls) == 1
    c.close()


def test_a_short_timeout_is_a_stuck_model_not_a_slow_thinker():
    e = ProviderError("timeout", "no answer")
    c, calls = _client([e])
    with pytest.raises(ProviderError):
        _run(c)
    assert len(calls) == 1
    c.close()


def test_a_model_that_had_started_is_not_asked_again():
    e = ProviderError("timeout", "started then stalled")
    e.heavy = True
    c, calls = _client([e])
    with pytest.raises(ProviderError):
        _run(c)
    assert len(calls) == 1
    c.close()


def test_the_header_wait_matches_the_first_word_wait():
    assert providers.HEADERS_MOST >= 120
    text = open(providers.__file__, encoding="utf-8").read()
    assert "read=min(FIRST_WORD * slow, HEADERS_MOST)" in text


# ---------------------------------------------------------------- the update card's notes
def test_the_update_card_shows_the_newest_lines_of_a_test_version():
    from lanterna import updates
    body = ("## 1.1.12b52 — test version\n\nFor testing.\n\n- **Newest.** It waits.\n- **Older.** Fixes.\n"
            "  - **Nested.** Part of the older one.\n- **Oldest.** From b45.\n")
    assert updates.release_notes(body, "1.1.12b52", 2) == ["Newest. It waits.", "Older. Fixes."]
    assert "Nested. Part of the older one." not in updates.release_notes(body, "1.1.12b52")
