"""Round 185 (1.1.12b21): data safety. A full or busy Google Drive keeps the account; a damaged chats file is set
aside instead of closing Lanterna; a deleted chat's number is never given to a new one; one Lanterna runs the
background jobs; a "write me later" task taken when Lanterna crashed runs again; a reminder whose notice failed comes
back; settings survive a held file; Lanterna's own spare copies are pruned; an update cut off half-way keeps the old
files."""
import base64
import json
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

from lanterna import sync, updates
from lanterna.config import Settings
from lanterna.store import Store
from test_sync import FakeGoogle, device, vault  # noqa: F401  (the fake vault)


# --- Google Drive: only a refused sign-in signs out ------------------------------------------
def _drive(handler):
    d = sync.Drive("rt", httpx.Client(transport=httpx.MockTransport(handler)))
    d._auth = lambda: {"Authorization": "Bearer x"}
    return d


def _refusal(status, reason):
    return lambda r: httpx.Response(status, json={"error": {"code": status, "errors": [{"reason": reason}]}})


@pytest.mark.parametrize("status, reason, kind", [
    (403, "storageQuotaExceeded", "full"), (403, "userRateLimitExceeded", "rate"), (403, "rateLimitExceeded", "rate"),
    (429, "", "rate"), (403, "insufficientPermissions", "auth"),
])
def test_drive_says_why_it_refused(status, reason, kind):
    with pytest.raises(sync.SyncError) as e:
        _drive(_refusal(status, reason)).find()
    assert e.value.kind == kind


def test_an_expired_access_token_is_renewed_once():
    calls = []

    def h(r):
        calls.append(1)
        return httpx.Response(401) if len(calls) == 1 else httpx.Response(200, json={"files": [{"id": "f1"}]})

    d = _drive(h)
    assert d.find() == "f1" and len(calls) == 2


def test_a_full_drive_keeps_the_account(tmp_path, vault, monkeypatch):  # noqa: F811
    st, se, s = device(tmp_path, "pc", FakeGoogle(), vault, monkeypatch)
    vault[sync.VAULT_TOKEN] = "rt-1"
    vault[sync.VAULT_KEY] = base64.b64encode(b"s" * 16 + b"k" * 32).decode()
    s.phase = "ready"

    def google(r):
        if "token" in str(r.url):
            return httpx.Response(200, json={"access_token": "a", "expires_in": 3600})
        return _refusal(403, "storageQuotaExceeded")(r)

    s.http = httpx.Client(transport=httpx.MockTransport(google))
    out = s.sync()
    assert out["phase"] == "error" and out["error"] == "drive_full"
    assert vault[sync.VAULT_TOKEN] == "rt-1" and sync.VAULT_KEY in vault
    assert s._wait_until > time.monotonic() + 600


def test_the_window_and_terminal_say_drive_full_in_words():
    ui = (Path(sync.__file__).with_name("ui") / "app.js").read_text(encoding="utf-8")
    tui = Path(sync.__file__).with_name("tui.py").read_text(encoding="utf-8")
    assert "drive_full: t(SYNC_ERR.drive_full)" in ui and '"drive_full":' in tui


# --- the chats file -------------------------------------------------------------------------
def test_a_damaged_chats_file_is_set_aside_not_deleted(tmp_path):
    f = tmp_path / "lanterna.db"
    f.write_bytes(b"not a database " * 200)
    s = Store(f)
    assert s.recovered.startswith("lanterna.db.broken-")
    assert (tmp_path / s.recovered).read_bytes().startswith(b"not a database")
    assert s.new_thread("works") >= 1
    assert (tmp_path / "lanterna.db.broken-note").read_text(encoding="utf-8") == s.recovered


def test_the_window_tells_once(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    from lanterna.app import Api
    f = tmp_path / "chats.db"
    f.write_bytes(b"garbage" * 500)
    a = Api(store=Store(f), scheduler=False)
    al = a.alerts()
    assert len(al) == 1 and al[0]["kind"] == "broken" and "chats.db.broken-" in al[0]["text"]
    assert Api(store=Store(f), scheduler=False).alerts() == []


def test_a_good_file_is_never_set_aside(tmp_path):
    f = tmp_path / "ok.db"
    s = Store(f)
    tid = s.new_thread("keep")
    s.close()
    s2 = Store(f)
    assert s2.recovered == "" and s2.thread(tid)["title"] == "keep"


def test_a_deleted_chats_number_is_not_given_again(tmp_path):
    s = Store(tmp_path / "t.db")
    a, b = s.new_thread("a"), s.new_thread("b")
    s.delete_thread(b)
    c = s.new_thread("c")
    assert c > b > a
    s.close()
    assert Store(tmp_path / "t.db").new_thread("d") > c       # remembered after a restart too


# --- one Lanterna runs the jobs --------------------------------------------------------------
def test_only_one_lanterna_takes_the_jobs(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    from lanterna.leader import Leader
    first = Leader()
    assert first.held()
    code = "import sys; sys.path.insert(0, sys.argv[1]); from lanterna.leader import Leader; print(Leader().held())"
    src = str(Path(updates.__file__).parents[1])
    other = lambda: subprocess.run([sys.executable, "-c", code, src], capture_output=True, text=True,  # noqa: E731
                                   env={**__import__("os").environ, "LANTERNA_HOME": str(tmp_path)}).stdout.strip()
    assert other() == "False"
    first.release()
    assert other() == "True"


# --- tasks and reminders ---------------------------------------------------------------------
def test_a_later_task_taken_before_a_crash_runs_again(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    from lanterna import app as appmod
    a = appmod.Api(store=Store(tmp_path / "t.db"), scheduler=False)
    tid = a.store.add_task("check the game", "once", "", 0, "", time.time() - 5)
    a.store.update_task(tid, paused=appmod.RUNNING)
    a.store.add_task("user paused", "day", "09:00", 0, "", time.time() + 99)
    paused = [x for x in a.store.tasks() if x["text"] == "user paused"][0]
    a.store.update_task(paused["id"], paused=1)
    assert a._resume_once() == 1
    got = {x["text"]: x["paused"] for x in a.store.tasks()}
    assert got == {"check the game": 0, "user paused": 1}


def test_a_reminder_whose_notice_failed_comes_back(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    from lanterna import notify, wake
    st = Store(tmp_path / "lanterna.db")
    rid = st.add_reminder("drink water", time.time() - 1)
    st.close()
    monkeypatch.setattr(wake, "running", lambda now=None: False)
    monkeypatch.setattr(wake, "sync", lambda *a, **k: True)
    monkeypatch.setattr(notify, "notify", lambda *a: False)
    monkeypatch.setattr("lanterna.config.Settings.load", classmethod(lambda cls: Settings(remind_closed=True)))
    wake.remind_now()
    st = Store(tmp_path / "lanterna.db")
    r = [x for x in st.reminders() if x["id"] == rid or x["text"] == "drink water"]
    assert r and all(not x.get("done") for x in r) and min(x["due"] for x in r) > time.time() + 500


# --- settings, spare copies, updates -----------------------------------------------------------
def test_settings_wait_for_a_held_file(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    real, tries = Path.replace, []

    def held(self, target):
        tries.append(1)
        if len(tries) < 3:
            raise PermissionError("in use")
        return real(self, target)

    monkeypatch.setattr(Path, "replace", held)
    Settings(name="Ann").save()
    monkeypatch.setattr(Path, "replace", real)
    assert Settings.load().name == "Ann" and len(tries) >= 3


def test_old_spare_copies_go_and_yours_stay(tmp_path, monkeypatch):
    import datetime as dt
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    from lanterna.app import Api
    from lanterna.config import data_dir
    a = Api(store=Store(tmp_path / "t.db"), scheduler=False)
    fb = data_dir() / "file-backups"
    old = (dt.date.today() - dt.timedelta(days=40)).isoformat()
    new = dt.date.today().isoformat()
    for d in (old, new, "my-notes"):
        (fb / d).mkdir(parents=True)
        (fb / d / "x.txt").write_text("x")
    live = a.store.new_thread("live")
    for t in (live, 999):
        (data_dir() / "code-undo" / str(t)).mkdir(parents=True)
    assert a.prune_own() == 2
    assert sorted(p.name for p in fb.iterdir()) == sorted([new, "my-notes"])
    assert [p.name for p in (data_dir() / "code-undo").iterdir()] == [str(live)]


def test_an_update_cut_off_half_way_keeps_the_old_files(tmp_path):
    app = tmp_path / "app"
    (app / updates.STAGE / "old").mkdir(parents=True)
    (app / updates.STAGE / "old" / "core.py").write_text("old")
    (app / updates.STAGE / updates.JOURNAL).write_text(json.dumps({"state": "swapping"}))
    updates.cleanup_app(app)
    assert (app / updates.STAGE / "old" / "core.py").exists()
    (app / updates.STAGE / updates.JOURNAL).write_text(json.dumps({"state": "done"}))
    updates.cleanup_app(app)
    assert not (app / updates.STAGE).exists()


def test_a_whole_swap_marks_itself_done(tmp_path):
    app = tmp_path / "app"
    (app / updates.STAGE / "new").mkdir(parents=True)
    (app / "a.py").write_text("v1")
    (app / updates.STAGE / "new" / "a.py").write_text("v2")
    updates.swap(app, ["a.py"], [], b"a.py\n")
    assert (app / "a.py").read_text() == "v2"
    assert json.loads((app / updates.STAGE / updates.JOURNAL).read_text())["state"] == "done"
