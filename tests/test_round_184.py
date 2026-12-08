"""Round 184 (1.1.12b20): model calls never hang, an empty answer moves on, Stop ends an answer at once,
the words so far stay on an error, and every error is said in plain words."""
import json
import threading
import time
from pathlib import Path

import httpx
import pytest

from lanterna import discovery, health, providers
from lanterna.discovery import Candidate
from lanterna.providers import PROVIDERS, Client, ProviderError, Thought
from lanterna.router import AllFailed, Router, Switched

UI = Path(__file__).resolve().parents[1] / "src" / "lanterna" / "ui"


@pytest.fixture(autouse=True)
def own_home(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    monkeypatch.setattr(discovery.keys, "get_key", lambda pid: None)


def data(*chunks) -> bytes:
    return "".join(f"data: {json.dumps(c)}\n\n" for c in chunks).encode() + b"data: [DONE]\n\n"


def word(text, end=None):
    return {"choices": [{"delta": {"content": text}, "finish_reason": end}]}


def client(handler, pid="groq") -> Client:
    return Client(PROVIDERS[pid], "k", transport=httpx.MockTransport(handler))


def ok(body: bytes):
    return lambda r: httpx.Response(200, content=body, headers={"content-type": "text/event-stream"})


# --- providers: what a stream can hide ---------------------------------------------------
def test_an_empty_answer_is_an_error_not_a_reply():
    c = client(ok(b"data: [DONE]\n\n"))
    with pytest.raises(ProviderError) as e:
        list(c.stream_chat("m", [{"role": "user", "content": "hi"}]))
    assert e.value.kind == "empty"


def test_only_thoughts_is_still_no_answer():
    body = data({"choices": [{"delta": {"reasoning": "hmm"}}]}, word("", "stop"))
    with pytest.raises(ProviderError) as e:
        list(client(ok(body)).stream_chat("m", [{"role": "user", "content": "hi"}]))
    assert e.value.kind == "empty"


def test_a_refused_answer_says_why():
    with pytest.raises(ProviderError) as e:
        list(client(ok(data(word("", "content_filter")))).stream_chat("m", []))
    assert e.value.kind == "empty" and "content_filter" in str(e.value)


@pytest.mark.parametrize("err, kind", [
    ({"message": "Rate limit exceeded", "code": 429}, "rate"),
    ({"message": "upstream broke", "code": 502}, "dropped"),
    ("RESOURCE_EXHAUSTED", "rate"),
])
def test_an_error_inside_the_stream_is_raised(err, kind):
    body = data(word("Hel"), {"error": err})
    with pytest.raises(ProviderError) as e:
        list(client(ok(body)).stream_chat("m", []))
    assert e.value.kind == kind


def test_finish_reason_error_with_nothing_written():
    with pytest.raises(ProviderError) as e:
        list(client(ok(data(word("", "error")))).stream_chat("m", []))
    assert e.value.kind == "dropped"


def test_a_normal_answer_still_flows():
    got = list(client(ok(data(word("Hel"), word("lo", "stop")))).stream_chat("m", []))
    assert "".join(x for x in got if isinstance(x, str)) == "Hello"


def test_still_working_lines_dont_keep_a_silent_model_for_ever(monkeypatch):
    monkeypatch.setattr(providers, "FIRST_WORD", 0.05)
    lines = (b": OPENROUTER PROCESSING\n\n" for _ in range(1000))

    class Slow(httpx.SyncByteStream):
        def __iter__(self):
            for x in lines:
                time.sleep(0.01)
                yield x

    c = client(lambda r: httpx.Response(200, stream=Slow(), headers={"content-type": "text/event-stream"}), "openrouter")
    t0 = time.monotonic()
    with pytest.raises(ProviderError) as e:
        list(c.stream_chat("m", []))
    assert e.value.kind == "timeout" and time.monotonic() - t0 < 5


def test_deep_thinking_waits_longer_for_the_first_word(monkeypatch):
    seen = {}
    real = Client._stream

    def spy(self, *a, **kw):
        seen["slow"] = kw.get("slow")
        return real(self, *a, **kw)

    monkeypatch.setattr(Client, "_stream", spy)
    list(client(ok(data(word("ok")))).stream_chat("m", [], depth="deep"))
    assert seen["slow"] == 2.0


# --- router ----------------------------------------------------------------------------------
def two(handlers):
    cands = [Candidate("groq", "a", 90), Candidate("groq", "b", 80)]
    return Router(cands, client_for=lambda pid: client(lambda r: handlers[json.loads(r.content)["model"]](r)))


def test_an_empty_answer_moves_on_to_the_next_model():
    r = two({"a": ok(b"data: [DONE]\n\n"), "b": ok(data(word("from b")))})
    got = list(r.stream([{"role": "user", "content": "hi"}]))
    assert any(isinstance(x, Switched) for x in got) and "from b" in got


def test_a_thought_then_silence_lets_the_next_model_answer():
    body = data({"choices": [{"delta": {"reasoning": "thinking…"}}]}, {"error": {"message": "broke", "code": 500}})
    r = two({"a": ok(body), "b": ok(data(word("from b")))})
    got = list(r.stream([{"role": "user", "content": "hi"}]))
    assert any(isinstance(x, Thought) for x in got) and "from b" in got


def test_a_model_that_broke_off_half_way_rests_before_the_next_answer():
    r = two({"a": ok(data(word("Half"), {"error": {"message": "gone", "code": 502}})), "b": ok(data(word("b")))})
    with pytest.raises(ProviderError):
        list(r.stream([{"role": "user", "content": "hi"}]))
    assert [c.model for c in r.available()] == ["b"]


def test_a_too_long_request_is_not_a_day_of_rest():
    bad = lambda q: httpx.Response(400, json={"error": {"message": "context length exceeded: reduce the length"}})  # noqa: E731
    r = Router([Candidate("groq", "a", 90)], client_for=lambda pid: client(bad))
    with pytest.raises(AllFailed):
        list(r.stream([{"role": "user", "content": "x"}]))
    left = r._until[("groq", "a")] - r._clock()
    assert 0 < left <= 120.01       # Windows clocks can add a hair


def test_tools_are_kept_when_the_400_was_about_something_else():
    calls = []

    def h(q):
        body = json.loads(q.content)
        calls.append("tools" in body)
        if len(calls) == 1:
            return httpx.Response(400, json={"error": {"message": "something odd"}})
        return httpx.Response(200, content=data(word("fine")), headers={"content-type": "text/event-stream"})

    r = Router([Candidate("groq", "a", 90), Candidate("groq", "b", 80)], client_for=lambda pid: client(h))
    tools = [{"type": "function", "function": {"name": "x", "parameters": {}}}]
    assert "fine" in list(r.stream([{"role": "user", "content": "x"}], tools=tools))
    assert calls == [True, False]
    assert ("groq", "a") in r.no_tools                 # it answered only without them: learnt


def test_a_400_about_tools_tries_a_model_that_can_use_them():
    def h(q):
        body = json.loads(q.content)
        if body["model"] == "a" and "tools" in body:
            return httpx.Response(400, json={"error": {"message": "tool_use_failed"}})
        return httpx.Response(200, content=data(word(body["model"])), headers={"content-type": "text/event-stream"})

    r = Router([Candidate("groq", "a", 90), Candidate("groq", "b", 80)], client_for=lambda pid: client(h))
    tools = [{"type": "function", "function": {"name": "x", "parameters": {}}}]
    got = list(r.stream([{"role": "user", "content": "x"}], tools=tools))
    assert "b" in got and ("groq", "a") in r.no_tools


def test_all_failed_says_limit_when_any_model_was_only_out_of_limits():
    def h(q):
        if json.loads(q.content)["model"] == "a":
            return httpx.Response(429, json={"error": {"message": "slow down"}}, headers={"retry-after": "900"})
        raise httpx.ConnectError("no route")

    r = Router([Candidate("groq", "a", 90), Candidate("gemini", "b", 80)], client_for=lambda pid: client(h, pid))
    with pytest.raises(AllFailed) as e:
        list(r.stream([{"role": "user", "content": "x"}]))
    assert e.value.kind == "rate"


def test_answers_side_by_side_dont_share_their_wait(monkeypatch):
    r = Router([Candidate("groq", "a", 90)], client_for=lambda pid: client(ok(data(word("x")))))
    seen = []

    def go():
        list(r.stream([{"role": "user", "content": "x"}], prefer_cloud=True))
        seen.append(getattr(r._here, "prefer_cloud", None))

    t = threading.Thread(target=go)
    t.start()
    t.join()
    assert seen == [True] and getattr(r._here, "prefer_cloud", None) is None


# --- discovery and health ---------------------------------------------------------------
def test_an_offline_start_is_not_kept_for_a_day(monkeypatch):
    monkeypatch.setattr(discovery, "configured_providers", lambda: ["groq"])
    monkeypatch.setattr(discovery, "discover", lambda *a, **k: [])
    assert discovery.cloud_models() == []
    assert not discovery._cache_file().exists()


def test_a_service_missing_from_the_list_is_asked_again_within_the_hour(monkeypatch):
    import datetime
    discovery.save_cache([Candidate("groq", "a", 90)], ["groq", "gemini"])
    d = json.loads(discovery._cache_file().read_text(encoding="utf-8"))
    assert d["missing"] == ["gemini"]
    assert discovery.load_cache(["groq", "gemini"]) is not None
    d["at"] = (datetime.datetime.now() - datetime.timedelta(hours=2)).isoformat(timespec="seconds")
    discovery._cache_file().write_text(json.dumps(d), encoding="utf-8")
    assert discovery.load_cache(["groq", "gemini"]) is None


@pytest.mark.parametrize("err, status", [
    (ProviderError("timeout", "slow"), "untested"), (ProviderError("network", "x"), "untested"),
    (ProviderError("other", "503", 503), "untested"), (ProviderError("rate", "x", 429), "limited"),
    (ProviderError("bad_request", "gone", 404), "unavailable"), (ProviderError("auth", "x", 401), "unavailable"),
])
def test_a_slow_moment_doesnt_rule_a_model_out(err, status):
    class C:
        def ping(self, m):
            raise err
    assert discovery._check(Candidate("groq", "a", 90), C()).status == status


def test_old_strikes_fade_after_a_calm_week():
    now = [1_000_000.0]
    h = health.Health(clock=lambda: now[0])
    for _ in range(3):
        h.bad("groq", "a", "timeout")
        now[0] += 4 * 24 * 3600
    assert h.bad("groq", "a", "timeout") == health.RESTS[3]
    now[0] += health.RESTS[3] + health.CALM + 1
    assert h.bad("groq", "a", "timeout") == health.RESTS[0]


# --- the summary keeps the old summary whole ------------------------------------------------
def test_the_summary_never_cuts_the_old_summary():
    from lanterna.chat import summarize
    seen = {}

    def quick(msgs):
        seen["body"] = msgs[1]["content"]
        return "new"

    old = "OLD-START " + "x" * 5000 + " OLD-END"
    msgs = [{"role": "user", "content": "y" * 5000, "at": None} for _ in range(30)]
    summarize(quick, old, msgs)
    assert "OLD-START" in seen["body"] and "OLD-END" in seen["body"] and len(seen["body"]) <= 24100


# --- Stop at once, and the words so far on an error -----------------------------------------
from test_tui import api  # noqa: E402,F401  (the fake model and vault)


def _conversation(monkeypatch, ask):
    from lanterna import app as app_mod

    class Fake:
        def __init__(self, *a, **kw):
            self.last_reply = ""
            self.out_of_rounds = False

        def ask(self, text, images=None):
            yield from ask(self)
    monkeypatch.setattr(app_mod, "Conversation", Fake)


def _until_done(api, sid, limit=8):  # noqa: F811
    t0, text = time.time(), ""
    while time.time() - t0 < limit:
        p = api.poll(sid)
        text += p.get("text") or ""
        if p.get("done"):
            return p, text
        time.sleep(0.02)
    raise AssertionError("the answer never ended")


def test_stop_ends_a_silent_answer_at_once(api, monkeypatch):  # noqa: F811
    from lanterna import app as app_mod
    monkeypatch.setattr(app_mod, "STOP_GRACE", 0.1)
    started, go_on = threading.Event(), threading.Event()

    def ask(conv):
        yield "Перша частина."
        started.set()
        go_on.wait(10)                              # the model says nothing for a long time
        yield " Друга частина."
        conv.last_reply = "Перша частина. Друга частина."
    _conversation(monkeypatch, ask)
    tid = api.new_thread()["id"]
    r = api.send(tid, "Розкажи")
    assert started.wait(5)
    t0 = time.time()
    assert api.stop_answer(r["stream"]) is True
    p, _ = _until_done(api, r["stream"], 3)
    assert time.time() - t0 < 2 and p["stopped"] is True and p["final"] == "Перша частина."
    assert [m["content"] for m in api.store.messages(tid)][-1] == "Перша частина."
    go_on.set()                                     # the model comes back later: nothing more is kept
    time.sleep(0.3)
    assert [m["role"] for m in api.store.messages(tid)] == ["user", "assistant"]


def test_the_words_so_far_stay_when_the_answer_breaks(api, monkeypatch):  # noqa: F811
    def ask(conv):
        yield "Половина відповіді"
        raise ProviderError("dropped", "connection reset")
    _conversation(monkeypatch, ask)
    tid = api.new_thread()["id"]
    r = api.send(tid, "Розкажи")
    p, text = _until_done(api, r["stream"])
    assert "Половина" in text and p["error"]["kind"] == "dropped" and p["error"]["partial"] is True


# --- plain words -----------------------------------------------------------------------------
def test_every_error_kind_has_plain_words():
    from lanterna.phoneapp import error_text
    for kind in ("timeout", "dropped", "bad_request", "other", "tools"):
        msg = error_text({"kind": kind, "message": "HTTP 500 raw english"}, "uk")
        assert msg and "raw english" not in msg
    assert "Ще раз" in error_text({"kind": "bad_request"}, "uk")


def test_the_window_and_terminal_map_the_new_kinds():
    js = (UI / "app.js").read_text(encoding="utf-8")
    assert 'k === "timeout" || k === "dropped"' in js and 'k === "bad_request"' in js and "p.error.partial" in js
    tui = (UI.parent / "tui.py").read_text(encoding="utf-8")
    body = tui[tui.index("def _error_text"):][:2500]
    assert 'kind in ("timeout", "dropped")' in body and "Error: {err}" not in body


def test_a_refusal_that_isnt_about_length_isnt_called_too_long(api, monkeypatch):  # noqa: F811
    def ask(conv):
        raise ProviderError("bad_request", "This model is no longer available to new users", 400)
        yield ""
    _conversation(monkeypatch, ask)
    tid = api.new_thread()["id"]
    p, _ = _until_done(api, api.send(tid, "Привіт")["stream"])
    assert p["error"]["kind"] == "other"

    def long(conv):
        raise ProviderError("bad_request", "context length exceeded", 400)
        yield ""
    _conversation(monkeypatch, long)
    p, _ = _until_done(api, api.send(api.new_thread()["id"], "Привіт")["stream"])
    assert p["error"]["kind"] == "bad_request"
