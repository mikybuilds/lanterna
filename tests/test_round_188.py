"""Round 188 (1.1.12b24): small files that matter are written whole or not at all, a deletion is remembered for
the sync for a year (not for ever), and a long chat with files keeps fitting the model."""
import os
import time
from pathlib import Path

import pytest

from lanterna import atomic, chat
from lanterna.store import TOMB_DAYS, Store

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "lanterna"


# ---------------------------------------------------------------- whole or not at all
def test_a_file_is_written_whole_and_nothing_is_left_beside_it(tmp_path):
    f = tmp_path / "index.json"
    f.write_text("old", encoding="utf-8")
    atomic.write_text(f, '{"files": {"a.py": "0.bak"}}')
    assert f.read_text(encoding="utf-8") == '{"files": {"a.py": "0.bak"}}'
    assert [p.name for p in tmp_path.iterdir()] == ["index.json"]


def test_a_file_held_open_a_moment_is_written_after_it(tmp_path, monkeypatch):
    f, real, tries = tmp_path / "mail.json", os.replace, []

    def busy(a, b):
        tries.append(1)
        if len(tries) < 3:
            raise PermissionError("in use")
        real(a, b)
    monkeypatch.setattr(atomic.os, "replace", busy)
    monkeypatch.setattr(atomic, "WAITS", (0, 0, 0, 0))
    atomic.write_text(f, "new")
    assert f.read_text(encoding="utf-8") == "new" and len(tries) == 3


def test_a_file_that_stays_held_keeps_the_old_text(tmp_path, monkeypatch):
    f = tmp_path / "swap.json"
    f.write_text("old", encoding="utf-8")
    monkeypatch.setattr(atomic.os, "replace", lambda a, b: (_ for _ in ()).throw(PermissionError("in use")))
    monkeypatch.setattr(atomic, "WAITS", (0,))
    with pytest.raises(PermissionError):
        atomic.write_text(f, "new")
    assert f.read_text(encoding="utf-8") == "old" and not (tmp_path / "swap.json.tmp").exists()


@pytest.mark.parametrize("name, line", [
    ("coder.py", 'atomic.write_text(d / "index.json"'),
    ("mail.py", "atomic.write_text(_file()"),
    ("updates.py", 'atomic.write_text(journal, json.dumps({"state": "done"}))'),
    ("discovery.py", "atomic.write_text(_cache_file()"),
    ("phone.py", "atomic.write_text(self._log_path()"),
])
def test_the_files_that_matter_use_it(name, line):
    assert line in (SRC / name).read_text(encoding="utf-8")


# ---------------------------------------------------------------- deletions for the sync
def test_a_deletion_is_remembered_for_a_year(tmp_path):
    s = Store(tmp_path / "l.db")
    try:
        now = time.time()
        old, new = now - (TOMB_DAYS + 5) * 86400, now - 10 * 86400
        s._db.execute("INSERT INTO deleted(uid, at) VALUES ('here-old', ?), ('here-new', ?)", (old, new))
        s._db.commit()
        s.import_sync({"deleted": {"there-old": old, "there-new": new}})
        left = {r[0] for r in s._db.execute("SELECT uid FROM deleted")}
        assert left == {"here-new", "there-new"}
    finally:
        s.close()


# ---------------------------------------------------------------- a long chat with files
def _file(name, n):
    return f"[File: {name}]\n```\n" + "x" * n + "\n```"


def test_a_short_chat_goes_as_it_is():
    h = [{"role": "user", "content": _file("a.txt", 5000)}, {"role": "assistant", "content": "ok"}]
    assert chat.fit_history(h) is h


def test_old_files_keep_their_start_and_the_newest_messages_stay_whole():
    h = []
    for i in range(6):
        h += [{"role": "user", "content": f"look at file {i}\n\n" + _file(f"f{i}.txt", 15000), "at": 1.0},
              {"role": "assistant", "content": f"answer {i}"}]
    out = chat.fit_history(h)
    size = sum(len(m["content"]) for m in out)
    assert size <= chat.HISTORY_BUDGET
    assert out[0]["content"].startswith("look at file 0\n\n[File: f0.txt]\n```\n" + "x" * chat.FILE_KEEP + "\n```\n[…the rest")
    assert "(15000 characters)" in out[0]["content"] and out[0]["at"] == 1.0
    assert out[-2:] == h[-2:]                                     # the newest exchange as it was
    assert [m["content"] for m in out if m["role"] == "assistant"] == [f"answer {i}" for i in range(6)]
    assert out[4] != h[4] and out[6] == h[6] and out[8] == h[8]                       # the oldest files went first, only as many as needed
    assert "x" * 15000 in h[0]["content"]                     # the saved chat itself is never changed


def test_the_model_gets_the_fitted_chat():
    assert "fit_history(recent_acts(self.history[-MAX_HISTORY:]))" in (SRC / "chat.py").read_text(encoding="utf-8")
