"""Round 187 (1.1.12b23): reminders keep their moment in another time zone, the chats file is written in WAL mode and
copied before a new Lanterna changes it, backups keep one a month for half a year, a paired phone checks a new
address before it sends its token, and files from the phone show how much went out with a Cancel."""
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import time
from pathlib import Path

import pytest

from lanterna import backup, phoneapp, wake
from lanterna.store import Store

ROOT = Path(__file__).resolve().parents[1]
PHONE = ROOT / "src" / "lanterna" / "phone_app" / "app.js"


# ---------------------------------------------------------------- reminders: an instant, not a clock reading
def test_the_windows_task_and_the_linux_timer_are_in_utc():
    when = 1_798_000_000.0
    utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(when))
    assert f"<StartBoundary>{utc}</StartBoundary>" in wake.task_xml(when, ["L.exe", "--remind"])
    assert f"OnCalendar={time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime(when))} UTC\n" in wake.timer_text(when)


class _One:
    def __init__(self, when):
        self.when = when

    def next_reminder(self):
        return self.when


def test_the_run_at_a_reminder_sets_the_alarm_again_even_when_nothing_changed(tmp_path, monkeypatch):
    monkeypatch.setattr(wake, "allowed", lambda: True)
    monkeypatch.setattr(wake, "data_dir", lambda: tmp_path)
    monkeypatch.setattr(wake, "_state", None)
    armed = []
    monkeypatch.setattr(wake, "arm", lambda when: armed.append(when) or True)
    now = 1_000_000.0
    store = _One(now + 3600)
    assert wake.sync(store, now=now) and wake.sync(store, now=now)
    assert len(armed) == 1                                   # the same time: the system isn't asked again
    assert wake.sync(store, now=now, force=True)
    assert len(armed) == 2                                   # the run at a reminder's time: always
    assert json.loads((tmp_path / "wake.json").read_text(encoding="utf-8"))["armed"] == now + 3600
    assert not (tmp_path / "wake.json.tmp").exists()


def test_remind_now_forces_the_alarm():
    src = (ROOT / "src" / "lanterna" / "wake.py").read_text(encoding="utf-8")
    assert "sync(store, on, now, closing=True, force=True)" in src


# ---------------------------------------------------------------- the chats file
def test_the_chats_file_uses_a_write_ahead_log(tmp_path):
    s = Store(tmp_path / "lanterna.db")
    try:
        assert s._db.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
        tid = s.new_thread("x")
        other = sqlite3.connect(tmp_path / "lanterna.db", timeout=0.2)
        other.execute("BEGIN IMMEDIATE")                     # another program is writing...
        assert s.thread(tid)["title"] == "x"                 # ...and this one still reads
        other.rollback()
        other.close()
    finally:
        s.close()


def test_a_network_folder_keeps_the_usual_journal(monkeypatch):
    s = Store(Path(":memory:"))
    real = s._db
    s.path = r"\\server\share\lanterna.db"
    called = []
    monkeypatch.setattr(s, "_db", type("D", (), {"execute": lambda *a: called.append(a)})())
    s._wal()
    assert not called
    real.close()


def test_a_new_lanterna_copies_the_chats_file_before_it_changes_it(tmp_path):
    db = tmp_path / "lanterna.db"
    s = Store(db)
    tid = s.new_thread("Old chat")
    s.close()
    assert not (tmp_path / "lanterna.db.before-update").exists()   # nothing to change: no copy
    con = sqlite3.connect(db)                                # an older Lanterna's file: a column it didn't have yet
    con.execute("ALTER TABLE threads DROP COLUMN pins_at")
    con.commit()
    con.close()
    s = Store(db)
    try:
        assert s.thread(tid)["title"] == "Old chat"
    finally:
        s.close()
    copy = sqlite3.connect(tmp_path / "lanterna.db.before-update")
    try:
        cols = {r[1] for r in copy.execute("PRAGMA table_info(threads)")}
        assert "pins_at" not in cols                         # the file as it was
        assert copy.execute("SELECT title FROM threads").fetchone()[0] == "Old chat"
    finally:
        copy.close()


def test_a_new_empty_file_gets_no_copy(tmp_path):
    Store(tmp_path / "fresh.db").close()
    assert not (tmp_path / "fresh.db.before-update").exists()


# ---------------------------------------------------------------- backups: one a month for half a year
def _files(tmp_path, days):
    out = []
    for i, d in enumerate(days):
        p = tmp_path / f"Lanterna backup {d}{backup.EXT}"
        p.write_bytes(b"x" * 100)
        os.utime(p, (1_700_000_000 + i * 1000,) * 2)
        out.append(p)
    return sorted(out, key=lambda p: p.stat().st_mtime, reverse=True)


def test_the_last_four_and_the_newest_of_each_of_six_months_stay(tmp_path):
    start = dt.date(2026, 1, 3)
    days = [(start + dt.timedelta(days=7 * i)).isoformat() for i in range(52)]    # a year of weekly backups
    files = _files(tmp_path, days)
    keep = [p.name[16:26] for p in files if p not in backup.to_remove(files)]
    assert keep[:4] == days[::-1][:4]
    months = sorted({d[:7] for d in keep})
    assert months == ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]
    for m in months:                                         # the newest of each month
        assert max(d for d in days if d.startswith(m)) in keep
    assert len(keep) <= backup.KEEP + backup.MONTHS


def test_a_much_smaller_backup_deletes_nothing(tmp_path, monkeypatch):
    files = _files(tmp_path, [f"2026-0{m}-01" for m in range(1, 9)])
    big = 64 * 1024
    for p in files[1:]:
        p.write_bytes(b"x" * big)
    files[0].write_bytes(b"x" * 1000)                        # the newest: almost empty
    assert backup._shrank(files)
    files[0].write_bytes(b"x" * big)
    assert not backup._shrank(files)


def test_the_window_says_so():
    ui = (ROOT / "src" / "lanterna" / "ui" / "app.js").read_text(encoding="utf-8")
    assert 't("Also kept: one backup a month for the last {m} months.", { m: s.months || 6 })' in ui


# ---------------------------------------------------------------- the phone checks a new address
class _Phones:
    def __init__(self, hashes):
        self.hashes = hashes

    def devices(self):
        return [{"hash": h} for h in self.hashes]


def test_the_ping_proves_it_knows_the_phones_token():
    token = "t" * 43
    h = hashlib.sha256(token.encode()).hexdigest()
    app = _Phones([h, "0" * 64])
    nonce = "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6"
    r = phoneapp.ping_answer(app, "n=" + nonce)
    assert r["lanterna"] == 1 and phoneapp.ping_proof(h, nonce) in r["proofs"] and len(r["proofs"]) == 2
    assert phoneapp.ping_answer(app, "") == {"lanterna": 1}             # an older phone app: as before
    assert phoneapp.ping_answer(app, "n=short") == {"lanterna": 1}
    assert phoneapp.ping_answer(app, "n=" + "x" * 16 + "%3Cb%3E") == {"lanterna": 1}


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_the_phone_works_out_the_same_proof():
    src = PHONE.read_text(encoding="utf-8")
    hexfn = re.search(r"const hex = .*\n", src).group(0)
    proof = re.search(r"async function proof[\s\S]*?\r?\n}\r?\n", src).group(0)
    token, nonce = "abc-ТОКЕН-" + "z" * 30, "0123456789abcdef0123"
    js = (f"const S = {{ token: {json.dumps(token)} }};\n{hexfn}{proof}"
          f"proof({json.dumps(nonce)}).then(x => process.stdout.write(x));")
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, encoding="utf-8")
    assert out.stdout == phoneapp.ping_proof(hashlib.sha256(token.encode()).hexdigest(), nonce), out.stderr


def test_the_phone_wants_the_proof_only_from_a_new_address():
    src = PHONE.read_text(encoding="utf-8")
    assert "const check = !pairing && !!S.token && base !== S.base && base !== location.origin" in src
    assert "j.bound.includes(await proof(nonce, new URL(base).host))" in src     # bound to the address (b30)
    assert "await pingSoon(linkTunnel, true)" in src and "await pingSoon(url, true)" in src   # pairing sends no token


# ---------------------------------------------------------------- files from the phone: how much, and Cancel
def test_files_from_the_phone_show_progress_and_can_be_cancelled():
    src = PHONE.read_text(encoding="utf-8")
    assert "x.upload.onprogress" in src and "up.cancel = () =>" in src
    assert 'if (e.message === "cancel" || (up && up.cancelled)) throw new Error("cancel");' in src   # never retried
    assert "if (up && up.cancelled && mine) mine.remove();" in src             # the text and files go back in the box
    for s in ("Sending files… {p}%", "Not sent.", "Cancel"):
        assert s in phoneapp.STRINGS
