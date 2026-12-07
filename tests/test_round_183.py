"""Round 183 (1.1.12b19): reliability. Lanterna keeps its own log of what went wrong (on this computer only, keys
masked, no chats); a damaged settings.json falls back to the last good copy instead of a fresh start; a value of the
wrong kind goes back to its default; one failing scheduler job no longer stops the others."""
from __future__ import annotations

import json
from pathlib import Path
import logging
import threading

import pytest

from lanterna import app as appmod, bugreport, config, errlog, i18n
from lanterna.config import Settings, config_dir


@pytest.fixture
def real_log(monkeypatch):
    """errlog writing to its file in this test's data folder (conftest keeps it in memory otherwise)."""
    monkeypatch.setattr(errlog, "_log", None)
    monkeypatch.setattr(errlog, "_seen", {})
    old = (__import__("sys").excepthook, threading.excepthook)
    yield errlog
    log = logging.getLogger("lanterna")
    for h in list(log.handlers):
        h.close()
        log.removeHandler(h)
    import faulthandler
    faulthandler.disable()
    if errlog._crash:
        errlog._crash.close()
        errlog._crash = None
    __import__("sys").excepthook, threading.excepthook = old


# ---------------------------------------------------------------- the log
def test_the_log_keeps_errors_with_where_and_masks_keys(real_log):
    try:
        raise RuntimeError("Groq said no to key " + "gsk" + "_abcdefghijklmnopqrstuvwxyz0123 for ann@example.com")
    except RuntimeError as e:
        real_log.error("send", e)
    text = (real_log.folder() / "lanterna.log").read_text(encoding="utf-8")
    assert "ERROR" in text and "send" in text and "Traceback" in text and "RuntimeError" in text
    assert "gsk_abcdef" not in text and "ann@example.com" not in text and "[hidden]" in text


def test_the_same_error_from_a_loop_is_written_once_a_minute(real_log):
    for _ in range(5):
        real_log.warn("sync", "no internet")
    text = (real_log.folder() / "lanterna.log").read_text(encoding="utf-8")
    assert text.count("no internet") == 1


def test_a_report_has_the_version_and_the_newest_lines(real_log):
    real_log.warn("health check", "Gemini didn't answer")
    r = real_log.report()
    assert r.startswith("Lanterna ") and "Python" in r and "Gemini didn't answer" in r
    assert len(real_log.errors_since(3600)) == 0                  # a warning is not an error
    try:
        1 / 0
    except ZeroDivisionError as e:
        real_log.error("scheduler: check_tasks", e)
    assert len(real_log.errors_since(3600)) == 1


def test_the_log_stays_small(real_log, monkeypatch):
    monkeypatch.setattr(errlog, "SAME_EVERY", 0)
    for i in range(4000):
        real_log.warn("x", f"line {i} " + "y" * 200)
    files = list(real_log.folder().glob("lanterna.log*"))
    assert sum(p.stat().st_size for p in files) < (errlog.KEEP + 1) * errlog.MAX_BYTES * 1.05


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_an_uncaught_error_in_a_thread_goes_to_the_log(real_log):
    real_log.setup()
    th = threading.Thread(target=lambda: 1 / 0, name="tasky")
    th.start()
    th.join()
    text = (real_log.folder() / "lanterna.log").read_text(encoding="utf-8")
    assert "uncaught in thread tasky" in text and "ZeroDivisionError" in text


def test_a_failed_reply_goes_to_the_log_with_its_traceback(real_log):
    try:
        raise ValueError("model answer was not JSON")
    except ValueError as e:
        bugreport.remember_error(type(e).__name__, str(e))
    text = (real_log.folder() / "lanterna.log").read_text(encoding="utf-8")
    assert "ValueError" in text and "Traceback" in text


def test_the_window_offers_the_log(real_log):
    a = appmod.Api()
    real_log.warn("x", "something")
    r = a.app_log()
    # (an answer still running from an earlier test may add its own error line: only this warning is counted on)
    assert "something" in r["text"] and isinstance(r["errors"], int)    # a warning isn't an error: see errors_since
    from lanterna import gui
    assert {"app_log", "open_log_folder"} <= set(gui.METHODS)


def test_the_log_never_writes_a_chat(real_log, monkeypatch):
    """The log gets where and what kind of error, not what the user wrote."""
    import inspect
    src = inspect.getsource(errlog)
    assert "content" not in src.split('"""', 2)[2]


# ---------------------------------------------------------------- settings
def test_a_damaged_settings_file_uses_the_last_good_copy():
    s = Settings.load()
    s.name, s.lang = "Ann", "uk"
    s.save()
    s.name = "Bo"
    s.save()
    (config_dir() / "settings.json").write_text('{"lang": "uk", "na', encoding="utf-8")   # cut off mid-write
    back = Settings.load()
    assert back.lang == "uk" and back.name == "Bo"          # the copy is the last save


def test_a_damaged_file_without_a_copy_starts_fresh_and_not_a_crash():
    (config_dir() / "settings.json").write_text("\x00\x00\x00", encoding="utf-8")
    assert Settings.load().lang == "en"
    (config_dir() / "settings.json").write_text("[1, 2]", encoding="utf-8")
    assert Settings.load().lang == "en"


def test_the_copy_is_always_a_good_file():
    s = Settings.load()
    s.name = "Ann"
    s.save()
    (config_dir() / "settings.json").write_text("{broken", encoding="utf-8")
    assert Settings.load().name == "Ann"
    s.name = "Cy"
    s.save()
    for f in ("settings.json", "settings.bak"):
        assert json.loads((config_dir() / f).read_text(encoding="utf-8"))["name"] == "Cy"


def test_a_value_of_the_wrong_kind_goes_back_to_its_default():
    good = Settings()
    raw = json.loads(json.dumps(config.asdict(good)))
    bools = [k for k, v in raw.items() if isinstance(v, bool)]
    strs = [k for k, v in raw.items() if isinstance(v, str)]
    dicts = [k for k, v in raw.items() if isinstance(v, dict)]
    raw[bools[0]], raw[strs[0]], raw[dicts[0]] = "yes", 5, []
    (config_dir() / "settings.json").write_text(json.dumps(raw), encoding="utf-8")
    s = Settings.load()
    assert getattr(s, bools[0]) == getattr(good, bools[0])
    assert getattr(s, strs[0]) == getattr(good, strs[0])
    assert getattr(s, dicts[0]) == getattr(good, dicts[0])


# ---------------------------------------------------------------- the scheduler
def test_one_failing_job_doesnt_stop_the_others(monkeypatch):
    a = appmod.Api()
    ran = []
    monkeypatch.setattr(a, "check_reminders", lambda: (_ for _ in ()).throw(RuntimeError("bad row")))
    for name in ("_arm_for_closed", "check_tasks", "check_morning", "check_agent", "finish_due", "check_backup",
                 "maintenance"):
        monkeypatch.setattr(a, name, lambda name=name: ran.append(name))
    from lanterna import wake
    monkeypatch.setattr(wake, "still_here", lambda: None)

    class Once:
        n = 0

        def wait(self, _):
            Once.n += 1
            if Once.n > 1:
                raise SystemExit

        def clear(self):
            pass
    a._wake = Once()
    with pytest.raises(SystemExit):
        a._reminder_loop()
    assert {"check_tasks", "check_morning", "check_backup", "maintenance"} <= set(ran)


# ---------------------------------------------------------------- answers: kept a little, one at a time per chat
from test_round_147 import _Fake  # noqa: E402
from test_round_178 import FakeCloudflared, _base, _model, _on, _pair, pa  # noqa: E402,F401
import httpx  # noqa: E402
import time  # noqa: E402

from lanterna import phoneapp  # noqa: E402


class _Slow(_Fake):
    """A model that writes its answer slowly, so a second send comes while it is still writing."""

    def __init__(self, replies, gate):
        super().__init__(replies)
        self.gate = gate

    def stream_chat(self, model, messages, tools=None, tool_choice="auto"):
        self.gate.wait(5)
        yield from super().stream_chat(model, messages, tools, tool_choice)


def _slow_model(api, replies):
    from lanterna.discovery import Candidate
    from lanterna.router import Router
    gate = threading.Event()
    fake = _Slow(replies, gate)
    router = Router([Candidate("groq", "fake-model", 50)], client_for=lambda pid: fake)
    router.current = router.candidates[0]
    api._get_router = lambda refresh=False: router
    return gate


def _done(api, sid):
    for _ in range(400):
        p = api.poll(sid)
        if p.get("done"):
            return p
        time.sleep(0.02)
    raise AssertionError("never done")


def test_a_lost_last_poll_can_ask_again_and_gets_the_whole_answer():
    a = appmod.Api()
    _model(a, [["Тиждень 3, день 2."]])
    tid = a.new_thread()["id"]
    sid = a.send(tid, "де я?")["stream"]
    first = _done(a, sid)
    again = a.poll(sid)                                           # the phone locked: that answer never arrived
    assert again["done"] and again["final"] == first["final"] == "Тиждень 3, день 2."
    assert a.poll("no-such")["error"]["kind"] == "gone"


def test_finished_answers_go_after_a_while(monkeypatch):
    a = appmod.Api()
    _model(a, [["ok"]])
    tid = a.new_thread()["id"]
    sid = a.send(tid, "hi")["stream"]
    _done(a, sid)
    monkeypatch.setattr(appmod, "STREAM_KEEP", -1)
    a._prune_streams()
    assert sid not in a._streams


def test_a_second_send_while_the_chat_answers_is_refused_not_mixed_in():
    a = appmod.Api()
    gate = _slow_model(a, [["перша"], ["друга"]])
    tid = a.new_thread()["id"]
    sid = a.send(tid, "одне")["stream"]
    assert a.running(tid) == sid
    r = a.send(tid, "друге")
    assert r == {"ok": False, "error": "busy", "stream": sid}
    assert a.send(tid, "", again=True)["error"] == "busy"           # Retry can't take back the question being answered
    assert [m["content"] for m in a.store.messages(tid)] == ["одне"]
    gate.set()
    _done(a, sid)
    assert not a.running(tid) and a.send(tid, "друге")["ok"]


def test_a_phone_finds_the_answer_still_being_written(pa):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    gate = _slow_model(api, [["Ось план."]])
    c = lambda call, **a: httpx.post(f"{_base(api)}/api/{call}", json=a, headers={"Authorization": "Bearer " + token}, timeout=20).json()  # noqa: E731
    tid = api.new_thread()["id"]
    r = c("send", tid=tid, text="план", rid="r1")
    assert c("send", tid=tid, text="план", rid="r1") == r               # the same send again: the same answer, once
    assert c("send", tid=tid, text="інше", rid="r2")["error"] == "busy"
    assert c("messages", tid=tid)["running"] == r["stream"]           # opened again: the phone picks it up
    gate.set()
    for _ in range(300):
        p = c("poll", sid=r["stream"], offset=0)
        if p.get("done"):
            break
        time.sleep(0.02)
    assert p["final"] == "Ось план." and c("messages", tid=tid)["running"] == ""
    assert [m["content"] for m in api.store.messages(tid)] == ["план", "Ось план."]


def test_answer_again_from_a_phone_that_doesnt_see_the_newest_is_refused(pa):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    _model(api, [["нове"]])
    c = lambda call, **a: httpx.post(f"{_base(api)}/api/{call}", json=a, headers={"Authorization": "Bearer " + token}, timeout=20).json()  # noqa: E731
    tid = api.store.new_thread("t")
    api.store.add(tid, "user", "старе питання")
    api.store.add(tid, "assistant", "стара відповідь")
    seen = c("messages", tid=tid)["messages"][-1]["at"]
    api.store.add(tid, "user", "нове питання з компʼютера")
    api.store.add(tid, "assistant", "нова відповідь")
    assert c("send", tid=tid, again=True, last=seen)["error"] == "stale"
    assert len(api.store.messages(tid)) == 4                           # nothing was taken back


def test_the_phone_hears_why_in_its_own_words():
    assert "Спробуй" in phoneapp.error_text({"kind": "rate"}, "uk") or "хвилин" in phoneapp.error_text({"kind": "rate"}, "uk")
    assert phoneapp.error_text({"kind": "network"}, "uk") == "Немає з'єднання. Перевір інтернет."
    assert "іншу" in phoneapp.error_text({"kind": "timeout", "message": "The read operation timed out"}, "uk")
    assert "read operation" not in phoneapp.error_text({"kind": "timeout", "message": "The read operation timed out"}, "uk")
    assert phoneapp.error_text({"kind": "gone"}, "uk") == ""
    for s in phoneapp.STRINGS:
        assert set(i18n.T_LANGS if hasattr(i18n, "T_LANGS") else ("uk", "it")) <= set(i18n._T.get(s, {})) or s == "Lanterna", s


def test_a_phone_list_that_cant_be_read_a_moment_never_unpairs(pa, monkeypatch):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    app = api.phone_app
    app._items = None                                                  # read from the file again
    real = type(app._path())

    def locked(self, *a, **k):
        raise PermissionError("in use")
    monkeypatch.setattr(real, "read_text", locked)
    r = httpx.post(f"{_base(api)}/api/threads", json={}, headers={"Authorization": "Bearer " + token}, timeout=20)
    assert r.status_code == 503
    monkeypatch.undo()


def test_an_error_inside_a_call_is_an_answer_not_a_dropped_connection(pa, monkeypatch):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    monkeypatch.setattr(api, "threads", lambda: (_ for _ in ()).throw(OSError("disk")))
    r = httpx.post(f"{_base(api)}/api/threads", json={}, headers={"Authorization": "Bearer " + token}, timeout=20)
    assert r.status_code == 500 and r.json() == {"error": "server"}


def test_cloudflared_that_stopped_is_started_again_a_little_later(pa, monkeypatch):  # noqa: F811
    api, cf, _ = pa
    _on(api)
    app = api.phone_app
    app.tunnel.state = "error"                                         # no internet when it started, a crash…
    starts = []
    real_on = app.turn_on
    monkeypatch.setattr(app, "turn_on", lambda: starts.append(1) or real_on())
    app._watch()
    for _ in range(100):
        if app.tunnel.state == "on":
            break
        time.sleep(0.02)
    app.tunnel.state = "error"                                         # down again at the next look,
    app._watch()                                                       # which comes before the wait is over
    assert len(starts) == 1 and app._fails == 1
    app.tunnel.state = "on"
    app._watch()
    assert app._fails == 0


def test_the_address_is_said_again_until_ntfy_took_it(pa, monkeypatch):  # noqa: F811
    api, _, nt = pa
    _on(api)
    app = api.phone_app
    said = []
    monkeypatch.setattr(app, "_tell", lambda code, url: said.append(url))
    app._said = ""                                                     # ntfy didn't take it
    app._posted = time.time() - 400
    app._watch()
    assert said == [app.tunnel.url]
    app._said = app.tunnel.url
    app._posted = time.time() - 400
    app._watch()
    assert said == [app.tunnel.url]                                    # taken: not again before REPOST_S


def test_a_full_list_drops_the_phone_unused_the_longest(pa):  # noqa: F811
    api, _, _ = pa
    _on(api)
    app = api.phone_app
    now = time.time()
    items = [{"id": f"d{i}", "name": f"P{i}", "hash": f"h{i}", "added": now - 100 + i, "seen": now - 10 * i}
             for i in range(phoneapp.MAX_DEVICES)]
    app._save_devices(items)
    app.new_code()
    _pair(api)
    ids = {d["id"] for d in app.devices()}
    assert "d0" in ids and f"d{phoneapp.MAX_DEVICES - 1}" not in ids   # the newest-used stays, the longest-unused goes


def test_the_phone_app_has_one_connection_layer():
    js = (Path(__file__).parents[1] / "src/lanterna/phone_app/app.js").read_text(encoding="utf-8")
    assert "signal: timeout(wait)" in js and "await refind()" in js and "rid: rid()" in js
    assert 'p.kind === "gone"' in js and "r.running" in js and "catchUp" in js and "keepDraft" in js
    assert "} catch { return; }" not in js                             # never stuck on "Looking for your computer…"
