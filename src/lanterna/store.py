"""Chats and messages in a local SQLite file (per-user data folder).

Every row also has a random `uid`, so the same chat can be recognised on another device when the user turns on
sync (sync.py). Deleted things leave a small note in `deleted` so they don't come back from another device.
"""
from __future__ import annotations

import contextlib
import json
import re
import sqlite3
import threading
import time
import uuid
from pathlib import Path

from .config import data_dir
from .roles import clean_helper

_SCHEMA = """
CREATE TABLE IF NOT EXISTS threads (id INTEGER PRIMARY KEY, title TEXT NOT NULL DEFAULT '', created REAL, updated REAL);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, thread INTEGER NOT NULL REFERENCES threads(id) ON DELETE CASCADE,
    role TEXT NOT NULL, content TEXT NOT NULL, model TEXT NOT NULL DEFAULT '', at REAL);
CREATE INDEX IF NOT EXISTS messages_thread ON messages(thread, id);
CREATE TABLE IF NOT EXISTS facts (id INTEGER PRIMARY KEY, text TEXT NOT NULL, at REAL);
CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY, text TEXT NOT NULL, due REAL NOT NULL,
    done INTEGER NOT NULL DEFAULT 0, created REAL);
CREATE TABLE IF NOT EXISTS deleted (uid TEXT PRIMARY KEY, at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value);
CREATE TRIGGER IF NOT EXISTS threads_top AFTER DELETE ON threads BEGIN
  INSERT OR REPLACE INTO meta(key, value)
  VALUES ('threads_top', max(OLD.id, coalesce((SELECT value FROM meta WHERE key = 'threads_top'), 0)));
END;
CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, text TEXT NOT NULL, every TEXT NOT NULL DEFAULT 'day',
    at TEXT NOT NULL DEFAULT '08:00', day INTEGER NOT NULL DEFAULT 0, only_if TEXT NOT NULL DEFAULT '',
    next REAL NOT NULL, last REAL NOT NULL DEFAULT 0, last_result TEXT NOT NULL DEFAULT '',
    paused INTEGER NOT NULL DEFAULT 0, thread INTEGER, created REAL);
CREATE TABLE IF NOT EXISTS helpers (id INTEGER PRIMARY KEY, uid TEXT NOT NULL, name TEXT NOT NULL,
    icon TEXT NOT NULL DEFAULT 'role', text TEXT NOT NULL DEFAULT '', examples TEXT NOT NULL DEFAULT '',
    created REAL, changed REAL NOT NULL DEFAULT 0);
CREATE UNIQUE INDEX IF NOT EXISTS helpers_uid ON helpers(uid);
"""
# columns added for sync (older databases get them on open)
_ADDED = {"threads": ["uid TEXT", "title_at REAL NOT NULL DEFAULT 0", "summary TEXT NOT NULL DEFAULT ''",
                      "summary_upto INTEGER NOT NULL DEFAULT 0", "pinned INTEGER NOT NULL DEFAULT 0",
                      "pinned_at REAL NOT NULL DEFAULT 0", "plan TEXT NOT NULL DEFAULT ''",
                      "folder TEXT NOT NULL DEFAULT ''", "folder_at REAL NOT NULL DEFAULT 0",
                      "role TEXT NOT NULL DEFAULT ''", "role_at REAL NOT NULL DEFAULT 0",
                      "pins TEXT NOT NULL DEFAULT ''", "pins_at REAL NOT NULL DEFAULT 0"], "messages": ["uid TEXT", "sent TEXT NOT NULL DEFAULT ''",
                                                                 "sources TEXT NOT NULL DEFAULT ''"],
          "facts": ["uid TEXT", "src TEXT NOT NULL DEFAULT ''"], "reminders": ["uid TEXT", "changed REAL NOT NULL DEFAULT 0",
                                                   "repeat TEXT NOT NULL DEFAULT ''"]}
MAX_FACTS = 60
TOMB_DAYS = 365          # how long a deletion is remembered for the sync (then a computer away longer can't undo it)
# A chat's pinned part: notes the model keeps up to date and files (a gym diary, a project plan). The model sees them
# with every message, so nothing in them is forgotten in a long chat.
MAX_NOTES = 4000
MAX_PIN_FILES = 12
MAX_PIN_TEXT = 60_000
_PIN_NAME = re.compile(r"[\x00-\x1f/\\:*?\"<>|]+")


def pin_name(name: str) -> str:
    """A pinned file's name: one line, no path, at most 60 characters ("" = no name)."""
    return " ".join(_PIN_NAME.sub(" ", str(name or "")).split())[:60].strip(" .")


def clean_pins(d) -> dict:
    """The pinned part of a chat in its stored form: {"notes": str, "files": [{"name", "text", "at"}]} (cut to size,
    no two files of the same name)."""
    d = d if isinstance(d, dict) else {}
    files, seen = [], set()
    for f in d.get("files") or []:
        if not isinstance(f, dict):
            continue
        name = pin_name(f.get("name"))
        if not name or name.casefold() in seen:
            continue
        seen.add(name.casefold())
        try:
            at = float(f.get("at") or 0)
        except (TypeError, ValueError):
            at = 0.0
        files.append({"name": name, "text": str(f.get("text") or "")[:MAX_PIN_TEXT], "at": at})
    return {"notes": str(d.get("notes") or "").strip()[:MAX_NOTES], "files": files[:MAX_PIN_FILES]}


def load_pins(raw: str) -> dict:
    try:
        return clean_pins(json.loads(raw)) if raw else clean_pins({})
    except ValueError:
        return clean_pins({})
_MARKS = re.compile(r"(\*\*|__|`)(?=\S)(.+?)(?<=\S)\1|(?<![\w*])([*_])(?=\S)([^*_\n]+?)(?<=\S)\3(?![\w*])")


def plain_fact(text: str) -> str:
    """A memory fact as plain text: models sometimes write *Title* or **word**, and the marks showed as they are."""
    return " ".join(_MARKS.sub(lambda m: m.group(2) or m.group(4), str(text or "")).split())
REPEATS = ("day", "weekday", "week", "month")      # a reminder that comes back; "" = once


def next_due(due: float, repeat: str, now: float) -> float:
    """The next time a repeating reminder comes back after `now`, at the same wall-clock time (local time, so a
    clock change doesn't shift it). Missed times (the PC was off) are skipped, not shown one by one.
    month: the same day of the month (the 31st becomes the last day in shorter months)."""
    import calendar
    import datetime as dt
    first = dt.datetime.fromtimestamp(due)
    t = first
    for n in range(1, 5000):
        if repeat == "month":
            y, m = divmod(first.month - 1 + n, 12)
            y, m = first.year + y, m + 1
            t = first.replace(year=y, month=m, day=min(first.day, calendar.monthrange(y, m)[1]))
        elif repeat == "week":
            t += dt.timedelta(days=7)
        else:
            t += dt.timedelta(days=1)
            while repeat == "weekday" and t.weekday() >= 5:
                t += dt.timedelta(days=1)
        if t.timestamp() > now:
            return t.timestamp()
    return now + 86400


def new_uid() -> str:
    return uuid.uuid4().hex


# A new chat's number is above every number a chat ever had: a deleted chat's settings (folder, code mode, morning
# card, Telegram chat) never pass to a new one. meta.threads_top is kept by the threads_top trigger.
_NEXT_THREAD = "(SELECT max(coalesce((SELECT max(id) FROM threads), 0), coalesce((SELECT value FROM meta WHERE key = 'threads_top'), 0)) + 1)"


class Store:
    def __init__(self, path: Path | None = None):
        self.path = path or data_dir() / "lanterna.db"
        self._lock = threading.Lock()
        self._read_db: sqlite3.Connection | None = None
        self._read_lock = threading.Lock()
        # a chat's notes and pinned files are read, changed and written back by the model's tools, the window and the
        # phone: one at a time, so one change never overwrites another (1.1.12b30)
        self.pins_lock = threading.RLock()
        self.recovered = ""                  # the damaged file's new name when Lanterna had to start a new one
        try:
            self._open()
        except sqlite3.DatabaseError as e:
            if not self._damaged():
                raise                        # locked by another program, or a bug: not a reason to set the chats aside
            self._set_aside(e)
            self._open()
        self.changes = 0                     # bumped on every write; sync uses it to know when to upload
        self.on_reminders = None             # called after a reminder is added, cancelled or snoozed
        # private chats: only in memory (negative ids), never in the database, the sync or a backup
        self._private: dict[int, dict] = {}
        self._next_private = -1

    def _damaged(self) -> bool:
        """SQLite's own check says the file is broken (not a database, a damaged page)."""
        if str(self.path) == ":memory:":
            return False
        try:
            db = sqlite3.connect(self.path)
            try:
                return str(db.execute("PRAGMA quick_check").fetchone()[0]).lower() != "ok"
            finally:
                db.close()
        except sqlite3.OperationalError as e:
            return not re.search(r"locked|busy|unable to open|readonly|disk i/o", str(e), re.I)
        except sqlite3.DatabaseError:
            return True

    def _set_aside(self, e: Exception) -> None:
        """A damaged chats file is renamed, never deleted (it can still be sent to someone who saves what is left),
        and an empty one takes its place: Lanterna starts instead of closing at once. The window says so."""
        try:
            self._db.close()
        except Exception:                     # noqa: BLE001  never opened
            pass
        path = Path(self.path)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        for tail in ("", "-wal", "-shm", "-journal"):
            f = path.with_name(path.name + tail)
            if f.exists():
                f.replace(path.with_name(f"{path.name}.broken-{stamp}{tail}"))
        self.recovered = f"{path.name}.broken-{stamp}"
        try:                                  # the window says so at its next start, even when the reminder helper found it
            path.with_name(path.name + ".broken-note").write_text(self.recovered, encoding="utf-8")
        except OSError:
            pass
        try:
            from . import errlog
            errlog.error("store: the chats file was damaged and set aside", e)
        except Exception:                     # noqa: BLE001
            pass

    def _open(self) -> None:
        self._db = sqlite3.connect(self.path, check_same_thread=False, timeout=10)
        self._db.row_factory = sqlite3.Row
        # SQLite's own lower() changes only Latin letters: lc() lowers any language ("Алергія" = "алергія")
        self._db.create_function("lc", 1, lambda s: (s or "").lower(), deterministic=True)
        with self._lock:
            self._wal()
            self._db.execute("PRAGMA foreign_keys = ON")
            self._before_change()
            self._db.executescript(_SCHEMA)
            with self._db:
                for table, cols in _ADDED.items():
                    have = {r[1] for r in self._db.execute(f"PRAGMA table_info({table})")}
                    for col in cols:
                        if col.split()[0] not in have:
                            self._db.execute(f"ALTER TABLE {table} ADD COLUMN {col}")
                    self._db.execute(f"UPDATE {table} SET uid=lower(hex(randomblob(16))) WHERE uid IS NULL")
                    self._db.execute(f"CREATE UNIQUE INDEX IF NOT EXISTS {table}_uid ON {table}(uid)")
                if "name" not in {r[1] for r in self._db.execute("PRAGMA table_info(tasks)")}:   # tasks have no uid
                    self._db.execute("ALTER TABLE tasks ADD COLUMN name TEXT NOT NULL DEFAULT ''")

    def _reader(self) -> sqlite3.Connection:
        """A read-only connection of this thread for long reads (chat search): with the write-ahead log it reads
        beside the writers, so a search through thousands of messages doesn't hold every chat up (third audit C14).
        Without the log (a network folder, a test in memory) the main connection, under the lock."""
        if str(self.path) == ":memory:" or str(self.path).startswith(("\\", "//")):
            return self._db
        r = self._read_db
        if r is not None:
            return r
        with self._read_lock:                           # the first searches at once open one, not one each (E12)
            if self._read_db is not None:
                return self._read_db
            try:
                with self._lock:
                    mode = self._db.execute("PRAGMA journal_mode").fetchone()[0]
                if str(mode).lower() != "wal":
                    return self._db
                r = sqlite3.connect(Path(self.path).resolve().as_uri() + "?mode=ro", uri=True, check_same_thread=False,
                                    timeout=10)
                r.row_factory = sqlite3.Row
                r.create_function("lc", 1, lambda s: (s or "").lower(), deterministic=True)
                self._read_db = r
            except (sqlite3.Error, ValueError, OSError):
                return self._db
        return r

    def _wal(self) -> None:
        """Write-ahead log: a write never blocks a read (the window, the terminal and the reminder helper open the same
        file), and a crash or power cut mid-write leaves the last good state. Not on a network folder (\\\\server\\...),
        where SQLite can't share it safely; there the usual journal stays."""
        if str(self.path) == ":memory:" or str(self.path).startswith(("\\\\", "//")):
            return
        try:
            self._db.execute("PRAGMA journal_mode=WAL")
        except sqlite3.OperationalError:      # another program holds it right now: next start
            pass

    def _before_change(self) -> None:
        """A new Lanterna that adds columns or tables copies the chats file first (lanterna.db.before-update), so an
        update that goes wrong can't take the chats with it. Only when there is something to change."""
        if str(self.path) == ":memory:":
            return
        try:
            tables = {r[0] for r in self._db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if "threads" not in tables:                       # a new, empty file: nothing to keep
                return
            names = {m.group(1) for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)", _SCHEMA)}
            missing = bool(names - tables) or any(
                col.split()[0] not in {r[1] for r in self._db.execute(f"PRAGMA table_info({table})")}
                for table, cols in _ADDED.items() for col in cols)
            if not missing:
                return
            path = Path(self.path)
            copy = sqlite3.connect(path.with_name(path.name + ".before-update"))
            try:
                self._db.backup(copy)
            finally:
                copy.close()
        except (sqlite3.Error, OSError) as e:
            try:
                from . import errlog
                errlog.warn("store", f"no copy before the update: {e}")
            except Exception:                 # noqa: BLE001
                pass

    def quick_check(self) -> str:
        """SQLite's own look at the chats file: "ok", or the first damage it found."""
        with self._lock:
            row = self._db.execute("PRAGMA quick_check(1)").fetchone()
        return str(row[0]) if row else "ok"

    def _q(self, sql: str, args: tuple = ()) -> list[dict]:
        with self._lock, self._db:
            if not sql.lstrip().upper().startswith("SELECT"):
                self.changes += 1
            return [dict(r) for r in self._db.execute(sql, args).fetchall()]

    def _tomb(self, table: str, where: str, args: tuple) -> None:
        """Notes the uids of rows about to be deleted (call inside the lock)."""
        now = time.time()
        self._db.executemany("INSERT OR REPLACE INTO deleted(uid, at) VALUES (?,?)",
                             [(r[0], now) for r in self._db.execute(f"SELECT uid FROM {table} WHERE {where}", args)])
        self.changes += 1

    # ---------------------------------------------------------------- private chats (memory only)
    def new_private(self) -> int:
        with self._lock:
            tid, self._next_private = self._next_private, self._next_private - 1
            now = time.time()
            self._private[tid] = {"title": "", "created": now, "updated": now, "msgs": []}
            return tid

    def forget_private(self, keep: int = 0) -> list[int]:
        """Drops the private chats (all but `keep`); returns their ids."""
        with self._lock:
            gone = [tid for tid in self._private if tid != keep]
            for tid in gone:
                del self._private[tid]
            return gone

    def new_thread(self, title: str = "") -> int:
        now = time.time()
        with self._lock, self._db:
            self.changes += 1
            return self._db.execute("INSERT INTO threads(id, uid, title, title_at, created, updated) VALUES (" + _NEXT_THREAD + ", ?,?,?,?,?)",
                                    (new_uid(), title, now if title else 0, now, now)).lastrowid

    def threads(self) -> list[dict]:
        """The chat list: pinned chats first, then the newest; each with its folder ("" = none)."""
        return self._q("SELECT id, title, updated, pinned, folder FROM threads ORDER BY pinned DESC, updated DESC")

    def thread(self, tid: int) -> dict | None:
        if tid < 0:
            p = self._private.get(tid)
            return {"id": tid, "title": p["title"], "updated": p["updated"], "private": True} if p else None
        r = self._q("SELECT id, title, updated, pinned FROM threads WHERE id=?", (tid,))
        return r[0] if r else None

    def rename(self, tid: int, title: str) -> None:
        if tid < 0:
            if tid in self._private:
                self._private[tid]["title"] = title.strip()[:80]
            return
        self._q("UPDATE threads SET title=?, title_at=? WHERE id=?", (title.strip()[:80], time.time(), tid))

    def pin(self, tid: int, on: bool = True) -> None:
        """Keeps a chat at the top of the list (synced; the newer pin or unpin wins). Private chats aren't kept."""
        if tid > 0:
            self._q("UPDATE threads SET pinned=?, pinned_at=? WHERE id=?", (1 if on else 0, time.time(), tid))

    # ---------------------------------------------------------------- folders for chats (the list on the left)
    def set_folder(self, tid: int, folder: str) -> None:
        """Puts a chat in a folder ("" = none). Synced: the newer move wins. Private chats aren't kept."""
        if tid > 0:
            self._q("UPDATE threads SET folder=?, folder_at=? WHERE id=?", (folder, time.time(), tid))

    def folders(self) -> dict[str, int]:
        """Folder name -> how many chats are in it."""
        return {r["folder"]: r["n"] for r in
                self._q("SELECT folder, count(*) AS n FROM threads WHERE folder!='' GROUP BY folder")}

    def move_folder(self, old: str, new: str) -> int:
        """Every chat of one folder goes to another ("" = out of folders): a folder renamed or deleted."""
        with self._lock, self._db:
            self.changes += 1
            return self._db.execute("UPDATE threads SET folder=?, folder_at=? WHERE folder=?",
                                    (new, time.time(), old)).rowcount

    # ---------------------------------------------------------------- a chat's role, and the user's own helpers
    def role(self, tid: int) -> str:
        """The chat's role: a built-in one's id (roles.ROLES), a helper's uid, or "" for none."""
        if tid < 0:
            return (self._private.get(tid) or {}).get("role", "")
        r = self._q("SELECT role FROM threads WHERE id=?", (tid,))
        return r[0]["role"] if r else ""

    def set_role(self, tid: int, role: str) -> None:
        """Synced like the folder: the newer choice wins. A private chat keeps it in memory only."""
        if tid < 0:
            if tid in self._private:
                self._private[tid]["role"] = role
            return
        self._q("UPDATE threads SET role=?, role_at=? WHERE id=?", (role, time.time(), tid))

    @staticmethod
    def _helper_row(r) -> dict:
        return {"id": r["uid"], "name": r["name"], "icon": r["icon"], "text": r["text"],
                "examples": [x for x in r["examples"].split("\n") if x]}

    def helpers(self) -> list[dict]:
        """The user's own helpers (roles they wrote themselves), in the order they were made."""
        return [self._helper_row(r) for r in self._q("SELECT uid, name, icon, text, examples FROM helpers ORDER BY created, id")]

    def helper(self, uid: str) -> dict | None:
        if not uid:
            return None
        r = self._q("SELECT uid, name, icon, text, examples FROM helpers WHERE uid=?", (str(uid),))
        return self._helper_row(r[0]) if r else None

    def save_helper(self, uid: str, name: str, icon: str, text: str, examples: list[str]) -> str:
        """Changes a helper, or adds one (uid "" or one that is gone); returns its uid. Synced: the newer change wins.
        The values come cleaned (roles.clean_helper)."""
        now, ex = time.time(), "\n".join(examples)
        with self._lock, self._db:
            self.changes += 1
            if uid and self._db.execute("UPDATE helpers SET name=?, icon=?, text=?, examples=?, changed=? WHERE uid=?",
                                        (name, icon, text, ex, now, uid)).rowcount:
                return uid
            uid = new_uid()
            self._db.execute("INSERT INTO helpers(uid, name, icon, text, examples, created, changed) VALUES (?,?,?,?,?,?,?)",
                             (uid, name, icon, text, ex, now, now))
            return uid

    def delete_helper(self, uid: str) -> bool:
        """Deletes a helper; it doesn't come back from another device. Its chats go on without a role (synced too)."""
        with self._lock, self._db:
            if not self._db.execute("SELECT 1 FROM helpers WHERE uid=?", (str(uid),)).fetchone():
                return False
            self._tomb("helpers", "uid=?", (str(uid),))
            self._db.execute("DELETE FROM helpers WHERE uid=?", (str(uid),))
            self._db.execute("UPDATE threads SET role='', role_at=? WHERE role=?", (time.time(), str(uid)))
            for p in self._private.values():
                if p.get("role") == uid:
                    p["role"] = ""
            return True

    def pins(self, tid: int) -> dict:
        """The chat's pinned notes and files (clean_pins form)."""
        if tid < 0:
            with self._lock:
                return clean_pins((self._private.get(tid) or {}).get("pins"))
        r = self._q("SELECT pins FROM threads WHERE id=?", (tid,))
        return load_pins(r[0]["pins"]) if r else clean_pins({})

    def set_pins(self, tid: int, d: dict) -> dict:
        """Keeps the chat's pinned part (synced: the newer change wins). Returns it as kept."""
        d = clean_pins(d)
        if tid < 0:
            with self._lock:
                if tid in self._private:
                    self._private[tid]["pins"] = d
            return d
        empty = not d["notes"] and not d["files"]
        with self._lock, self._db:
            self.changes += 1
            self._db.execute("UPDATE threads SET pins=?, pins_at=? WHERE id=?",
                             ("" if empty else json.dumps(d, ensure_ascii=False), time.time(), tid))
        return d

    def summary(self, tid: int) -> tuple[str, int]:
        """A long chat's summary of its older part and how many of its first messages it covers."""
        if tid < 0:
            return "", 0
        r = self._q("SELECT summary, summary_upto FROM threads WHERE id=?", (tid,))
        return (r[0]["summary"], r[0]["summary_upto"]) if r else ("", 0)

    def set_summary(self, tid: int, text: str, upto: int) -> None:
        # not counted as a change: the summary stays on this device (each device makes its own), no sync upload
        if tid < 0:
            return
        with self._lock, self._db:
            self._db.execute("UPDATE threads SET summary=?, summary_upto=? WHERE id=?", (text, int(upto), tid))

    def plan(self, tid: int) -> str:
        """The chat's task list (plans.py keeps its form), "" = none."""
        if tid < 0:
            return (self._private.get(tid) or {}).get("plan", "")
        r = self._q("SELECT plan FROM threads WHERE id=?", (tid,))
        return r[0]["plan"] if r else ""

    def set_plan(self, tid: int, raw: str) -> None:
        # not counted as a change, like the summary: a plan belongs to the work going on on this device
        if tid < 0:
            with self._lock:
                if tid in self._private:
                    self._private[tid]["plan"] = raw
            return
        with self._lock, self._db:
            self._db.execute("UPDATE threads SET plan=? WHERE id=?", (raw or "", tid))

    def delete_thread(self, tid: int) -> None:
        if tid < 0:
            with self._lock:
                self._private.pop(tid, None)
            return
        with self._lock, self._db:
            self._tomb("threads", "id=?", (tid,))
            self._db.execute("DELETE FROM threads WHERE id=?", (tid,))

    def add(self, tid: int, role: str, content: str, model: str = "", sent: str = "", sources: str = "") -> None:
        now = time.time()
        if tid < 0:
            with self._lock:
                p = self._private.get(tid)
                if p is not None:
                    p["msgs"].append({"role": role, "content": content, "model": model, "at": now, "sent": sent,
                                      "sources": sources})
                    p["updated"] = now
            return
        with self._lock, self._db:
            self.changes += 1
            self._db.execute("INSERT INTO messages(uid, thread, role, content, model, at, sent, sources) "
                             "VALUES (?,?,?,?,?,?,?,?)", (new_uid(), tid, role, content, model, now, sent, sources))
            self._db.execute("UPDATE threads SET updated=? WHERE id=?", (now, tid))

    def trim_tail(self, tid: int, n: int) -> None:
        """Removes the last n messages of a chat (answer again / edit the last message); other devices drop them too."""
        if n <= 0:
            return
        if tid < 0:
            with self._lock:
                p = self._private.get(tid)
                if p is not None:
                    del p["msgs"][-n:]
            return
        where = "id IN (SELECT id FROM messages WHERE thread=? ORDER BY id DESC LIMIT ?)"
        with self._lock, self._db:
            self._tomb("messages", where, (tid, n))
            self._db.execute(f"DELETE FROM messages WHERE {where}", (tid, n))

    def shown_somewhere(self, path: str) -> bool:
        """An answer showed this file in the chat (its "shown" list in sources)."""
        # the JSON may spell the path with \\u escapes or not: the answers that showed anything, newest first, parsed
        rows = self._q("SELECT sources FROM messages WHERE role='assistant' AND instr(sources, '\"shown\"') > 0 "
                       "ORDER BY id DESC LIMIT 2000")
        if any(_in_shown(r.get("sources") or "", str(path)) for r in rows):
            return True
        with self._lock:                                # private chats live only in memory (sixteenth audit P9)
            mine = [m.get("sources") for c in self._private.values() for m in c.get("msgs", [])
                    if m.get("role") == "assistant" and m.get("sources")]
        return any(_in_shown(x if isinstance(x, str) else json.dumps(x), str(path)) for x in mine)

    def messages(self, tid: int) -> list[dict]:
        if tid < 0:
            with self._lock:
                return [dict(m) for m in (self._private.get(tid) or {}).get("msgs", [])]
        return self._q("SELECT role, content, model, at, sent, sources FROM messages WHERE thread=? ORDER BY id", (tid,))

    def search(self, query: str, limit: int = 40) -> list[dict]:
        """Chats whose name or messages contain the words (any case, any language), newest first, with a snippet
        around the first match: [{id, title, updated, hits, snippet}]."""
        q = " ".join((query or "").split()).lower()
        if len(q) < 2:
            return []
        like = "%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
        reader = self._reader()
        # one reading connection for every thread (pywebview starts a thread per call: fourth audit D6)
        with (self._lock if reader is self._db else self._read_lock):
            rows = reader.execute(
                "SELECT t.id, t.title, t.updated, (SELECT COUNT(*) FROM messages m WHERE m.thread=t.id AND lc(m.content) LIKE ? ESCAPE '\\') AS hits,"
                " (SELECT m.content FROM messages m WHERE m.thread=t.id AND lc(m.content) LIKE ? ESCAPE '\\' ORDER BY m.id LIMIT 1) AS first"
                " FROM threads t WHERE lc(t.title) LIKE ? ESCAPE '\\' OR EXISTS (SELECT 1 FROM messages m WHERE m.thread=t.id AND lc(m.content) LIKE ? ESCAPE '\\')"
                " ORDER BY t.updated DESC LIMIT ?", (like, like, like, like, int(limit))).fetchall()
        out = []
        for r in rows:
            text = " ".join((r["first"] or "").split())
            i = text.lower().find(q)
            snippet = ""
            if i >= 0:
                a, b = max(0, i - 40), min(len(text), i + len(q) + 80)
                snippet = ("…" if a else "") + text[a:b] + ("…" if b < len(text) else "")
            out.append({"id": r["id"], "title": r["title"], "updated": r["updated"], "hits": r["hits"], "snippet": snippet})
        return out

    # memory: short facts about the user, shown to the model in the system prompt
    def add_fact(self, text: str, force: bool = False, src: str = "") -> int:
        """The new fact's id; 0 if it is already there; -1 if memory is full (nothing old is dropped behind the
        user's back: they choose what to forget). force: the user added it by hand, so it goes in anyway.
        src: where it came from — "you" (typed in Settings), "chat:<chat uid>" (the model saved it in that chat),
        "auto:<chat uid>" (memory that updates itself noticed it there); "" = not known (older facts)."""
        text = plain_fact(text)
        if not text:
            return 0
        with self._lock, self._db:
            if self._db.execute("SELECT 1 FROM facts WHERE lc(text)=lc(?)", (text,)).fetchone():
                return 0
            if not force and self._db.execute("SELECT COUNT(*) FROM facts").fetchone()[0] >= MAX_FACTS:
                return -1
            self.changes += 1
            return self._db.execute("INSERT INTO facts(uid, text, at, src) VALUES (?,?,?,?)",
                                    (new_uid(), text, time.time(), str(src or "")[:60])).lastrowid

    def facts(self) -> list[dict]:
        """Shown and sent without Markdown marks (facts saved before 1.1.4 may have them; the saved text stays)."""
        rows = self._q("SELECT f.id, f.text, f.at, f.src, t.id AS chat, t.title AS chat_title FROM facts f "
                       "LEFT JOIN threads t ON t.uid = substr(f.src, instr(f.src, ':') + 1) AND instr(f.src, ':') > 0 "
                       "ORDER BY f.id")
        return [{**f, "text": plain_fact(f["text"]) or f["text"], "chat": f["chat"] or 0, "chat_title": f["chat_title"] or ""}
                for f in rows]

    def thread_uid(self, tid: int) -> str:
        """A chat's uid (the same on every synced computer); "" for none or a private chat."""
        if tid <= 0:
            return ""
        r = self._q("SELECT uid FROM threads WHERE id=?", (int(tid),))
        return r[0]["uid"] or "" if r else ""

    def delete_fact(self, fid: int) -> None:
        with self._lock, self._db:
            self._tomb("facts", "id=?", (fid,))
            self._db.execute("DELETE FROM facts WHERE id=?", (fid,))

    def forget_facts(self, text: str) -> int:
        text = text.strip()
        if not text:
            return 0
        with self._lock, self._db:
            self._tomb("facts", "instr(lc(text), lc(?)) > 0", (text,))
            return self._db.execute("DELETE FROM facts WHERE instr(lc(text), lc(?)) > 0", (text,)).rowcount

    # reminders
    def _reminders_changed(self) -> None:
        """Tells the app (it moves the alarm that shows them while Lanterna is closed, see wake.py)."""
        if self.on_reminders:
            try:
                self.on_reminders()
            except Exception:                                # noqa: BLE001  never breaks saving a reminder
                pass

    def add_reminder(self, text: str, due: float, repeat: str = "") -> int:
        repeat = repeat if repeat in REPEATS else ""
        with self._lock, self._db:
            self.changes += 1
            now = time.time()
            rid = self._db.execute("INSERT INTO reminders(uid, text, due, created, changed, repeat) VALUES (?,?,?,?,?,?)",
                                   (new_uid(), text, due, now, now, repeat)).lastrowid
        self._reminders_changed()
        return rid

    def reminders(self) -> list[dict]:
        return self._q("SELECT id, text, due, repeat FROM reminders WHERE done=0 ORDER BY due")

    def next_reminder(self) -> float | None:
        """When the next reminder is due (None: there are none)."""
        with self._lock:
            r = self._db.execute("SELECT MIN(due) FROM reminders WHERE done=0").fetchone()
        return r[0] if r and r[0] is not None else None

    def cancel_reminder(self, rid: int) -> bool:
        with self._lock, self._db:
            self.changes += 1
            ok = self._db.execute("UPDATE reminders SET done=2, changed=? WHERE id=? AND done=0", (time.time(), rid)).rowcount > 0
        self._reminders_changed()
        return ok

    def take_due(self, now: float | None = None) -> list[dict]:
        """Reminders whose time has come; each is returned once, also when two Lanterna programs share the database
        (the window and the terminal, or the run at a reminder's time while Lanterna is closed): the first one to
        look takes them, the other waits for it and finds them done. A one-time one is marked done; a repeating one
        moves on to its next time."""
        now = time.time() if now is None else now
        with self._lock, self._db:
            if not self._db.in_transaction:
                self._db.execute("BEGIN IMMEDIATE")             # holds the write lock from the look to the mark
            rows = [dict(r) for r in self._db.execute(
                "SELECT id, text, due, repeat FROM reminders WHERE done=0 AND due<=? ORDER BY due", (now,))]
            for r in rows:
                if r["repeat"] in REPEATS:
                    self._db.execute("UPDATE reminders SET due=?, changed=? WHERE id=?",
                                     (next_due(r["due"], r["repeat"], now), now, r["id"]))
                else:
                    self._db.execute("UPDATE reminders SET done=1, changed=? WHERE id=?", (now, r["id"]))
            if rows:
                self.changes += 1
            return rows

    def snooze_reminder(self, rid: int, minutes: float = 10, now: float | None = None) -> int:
        """Shows the reminder again in `minutes`. A one-time one comes back itself; for a repeating one a one-time
        copy is made (its regular time stays). The id of the reminder that will come back, 0 if there is none
        (unknown, or cancelled in the meantime)."""
        now = time.time() if now is None else now
        minutes = max(1.0, min(float(minutes), 24 * 60))
        with self._lock, self._db:
            r = self._db.execute("SELECT id, text, repeat, done FROM reminders WHERE id=?", (int(rid),)).fetchone()
            if not r or r["done"] == 2:
                return 0
            self.changes += 1
            if r["repeat"] in REPEATS:
                rid = self._db.execute("INSERT INTO reminders(uid, text, due, created, changed) VALUES (?,?,?,?,?)",
                                       (new_uid(), r["text"], now + minutes * 60, now, now)).lastrowid
            else:
                self._db.execute("UPDATE reminders SET due=?, done=0, changed=? WHERE id=?",
                                 (now + minutes * 60, now, r["id"]))
                rid = r["id"]
        self._reminders_changed()
        return rid

    # regular tasks (this device only: not synced, so two computers never run the same task)
    _TASK_FIELDS = {"text", "name", "every", "at", "day", "only_if", "next", "last", "last_result", "paused", "thread"}

    def add_task(self, text: str, every: str, at: str, day: int, only_if: str, next_at: float, name: str = "") -> int:
        with self._lock, self._db:
            return self._db.execute("INSERT INTO tasks(text, name, every, at, day, only_if, next, created) "
                                    "VALUES (?,?,?,?,?,?,?,?)",
                                    (text, name, every, at, int(day), only_if, next_at, time.time())).lastrowid

    def tasks(self) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self._db.execute("SELECT * FROM tasks ORDER BY id")]

    def task(self, task_id: int) -> dict | None:
        with self._lock:
            r = self._db.execute("SELECT * FROM tasks WHERE id=?", (int(task_id),)).fetchone()
            return dict(r) if r else None

    def update_task(self, task_id: int, **fields) -> None:
        fields = {k: v for k, v in fields.items() if k in self._TASK_FIELDS}
        if fields:
            with self._lock, self._db:
                self._db.execute(f"UPDATE tasks SET {', '.join(f'{k}=?' for k in fields)} WHERE id=?",
                                 (*fields.values(), int(task_id)))

    def delete_task(self, task_id: int) -> bool:
        with self._lock, self._db:
            return self._db.execute("DELETE FROM tasks WHERE id=?", (int(task_id),)).rowcount > 0

    def due_tasks(self, now: float) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self._db.execute("SELECT * FROM tasks WHERE paused=0 AND next<=? ORDER BY next", (now,))]

    # ---------------------------------------------------------------- sync
    def export_sync(self) -> dict:
        """Everything that is synced, keyed by uid (see sync.merge)."""
        with self._lock:
            q = lambda sql: [dict(r) for r in self._db.execute(sql)]   # noqa: E731
            tuid = {r["id"]: r["uid"] for r in q("SELECT id, uid FROM threads")}
            snap = {
                "threads": {r["uid"]: {"title": r["title"], "title_at": r["title_at"], "created": r["created"],
                                       **({"pinned": r["pinned"], "pinned_at": r["pinned_at"]} if r["pinned_at"] else {}),
                                       **({"folder": r["folder"], "folder_at": r["folder_at"]} if r["folder_at"] else {}),
                                       **({"role": r["role"], "role_at": r["role_at"]} if r["role_at"] else {}),
                                       **({"pins": load_pins(r["pins"]), "pins_at": r["pins_at"]} if r["pins_at"] else {})}
                            for r in q("SELECT uid, title, title_at, created, pinned, pinned_at, folder, folder_at, "
                                       "role, role_at, pins, pins_at FROM threads")},
                "helpers": {r["uid"]: {"name": r["name"], "icon": r["icon"], "text": r["text"],
                                       "examples": [x for x in r["examples"].split("\n") if x],
                                       "created": r["created"], "changed": r["changed"]}
                            for r in q("SELECT uid, name, icon, text, examples, created, changed FROM helpers")},
                "messages": {r["uid"]: {"thread": tuid[r["thread"]], "role": r["role"], "content": r["content"],
                                        "model": r["model"], "at": r["at"]}
                             for r in q("SELECT uid, thread, role, content, model, at FROM messages") if r["thread"] in tuid},
                "facts": {r["uid"]: {"text": r["text"], "at": r["at"], "src": r["src"]}
                          for r in q("SELECT uid, text, at, src FROM facts")},
                "reminders": {r["uid"]: {"text": r["text"], "due": r["due"], "done": r["done"], "created": r["created"],
                                         "changed": r["changed"], "repeat": r["repeat"]}
                              for r in q("SELECT uid, text, due, done, created, changed, repeat FROM reminders")},
                "deleted": {r["uid"]: r["at"] for r in q("SELECT uid, at FROM deleted")},
            }
        if not snap["helpers"]:               # none: the copy looks the same as an older Lanterna's (sync.merge)
            del snap["helpers"]
        return snap

    def import_sync(self, snap: dict) -> int:
        """Brings this database in line with a merged snapshot. Local ids of existing rows stay the same
        (so an open chat stays open). Returns how many rows were added, changed or removed."""
        n = 0
        with self._lock, self._db:
            db = self._db
            # a deletion is remembered for a year (every computer syncs it by then), so the list doesn't grow for ever
            cutoff = time.time() - TOMB_DAYS * 86400
            db.execute("DELETE FROM deleted WHERE at < ?", (cutoff,))
            gone = {u: at for u, at in snap.get("deleted", {}).items() if (at or 0) >= cutoff}
            db.executemany("INSERT OR REPLACE INTO deleted(uid, at) VALUES (?,?)", list(gone.items()))
            gone = {r[0] for r in db.execute("SELECT uid FROM deleted")}     # deleted here or there: never brought back
            shorter = set()                     # chats that lost messages: their summary counted those (second audit B7)
            for table in ("threads", "messages", "facts", "reminders", "helpers"):
                for uid, tid in db.execute(f"SELECT uid, {'thread' if table == 'messages' else '0'} FROM {table}").fetchall():
                    if uid in gone:
                        db.execute(f"DELETE FROM {table} WHERE uid=?", (uid,))
                        shorter.add(tid)
                        n += 1
            shorter.discard(0)
            if shorter:                         # summary_upto is a count of first messages: made again when needed
                db.executemany("UPDATE threads SET summary='', summary_upto=0 WHERE id=?", [(t,) for t in shorter])
            ids = {r[0]: r[1] for r in db.execute("SELECT uid, id FROM threads")}
            for uid, t in snap.get("threads", {}).items():
                pin, pin_at = 1 if t.get("pinned") else 0, t.get("pinned_at") or 0
                folder, folder_at = str(t.get("folder") or "")[:40], t.get("folder_at") or 0
                role, role_at = str(t.get("role") or "")[:40], t.get("role_at") or 0
                pins_at = t.get("pins_at") or 0
                pins = clean_pins(t.get("pins"))
                pins = "" if not pins["notes"] and not pins["files"] else json.dumps(pins, ensure_ascii=False)
                if uid in ids:
                    n += db.execute("UPDATE threads SET title=?, title_at=? WHERE uid=? AND title_at<?",
                                    (t["title"], t["title_at"], uid, t["title_at"])).rowcount
                    if pin_at:
                        n += db.execute("UPDATE threads SET pinned=?, pinned_at=? WHERE uid=? AND pinned_at<?",
                                        (pin, pin_at, uid, pin_at)).rowcount
                    if folder_at:
                        n += db.execute("UPDATE threads SET folder=?, folder_at=? WHERE uid=? AND folder_at<?",
                                        (folder, folder_at, uid, folder_at)).rowcount
                    if role_at:
                        n += db.execute("UPDATE threads SET role=?, role_at=? WHERE uid=? AND role_at<?",
                                        (role, role_at, uid, role_at)).rowcount
                    if pins_at:
                        n += db.execute("UPDATE threads SET pins=?, pins_at=? WHERE uid=? AND pins_at<?",
                                        (pins, pins_at, uid, pins_at)).rowcount
                elif uid not in gone:
                    ids[uid] = db.execute("INSERT INTO threads(id, uid, title, title_at, created, updated, pinned, pinned_at,"
                                          " folder, folder_at, role, role_at, pins, pins_at) VALUES (" + _NEXT_THREAD + ", ?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                          (uid, t["title"], t["title_at"], t["created"], t["created"], pin, pin_at,
                                           folder, folder_at, role, role_at, pins, pins_at)).lastrowid
                    n += 1
            have = {r[0] for r in db.execute("SELECT uid FROM helpers")}
            for uid, hp in snap.get("helpers", {}).items():
                c, at = clean_helper(hp), hp.get("changed") or 0
                if not c["name"] or uid in gone:
                    continue
                vals = (c["name"], c["icon"], c["text"], "\n".join(c["examples"]), at)
                if uid in have:
                    n += db.execute("UPDATE helpers SET name=?, icon=?, text=?, examples=?, changed=? WHERE uid=? AND changed<?",
                                    (*vals, uid, at)).rowcount
                else:
                    db.execute("INSERT INTO helpers(name, icon, text, examples, changed, uid, created) VALUES (?,?,?,?,?,?,?)",
                               (*vals, uid, hp.get("created") or at))
                    n += 1
            have = {r[0] for r in db.execute("SELECT uid FROM messages")}
            for uid, m in sorted(snap.get("messages", {}).items(), key=lambda kv: kv[1]["at"] or 0):
                if uid not in have and uid not in gone and m["thread"] in ids:
                    db.execute("INSERT INTO messages(uid, thread, role, content, model, at) VALUES (?,?,?,?,?,?)",
                               (uid, ids[m["thread"]], m["role"], m["content"], m["model"], m["at"]))
                    db.execute("UPDATE threads SET updated=max(coalesce(updated,0), ?) WHERE id=?", (m["at"] or 0, ids[m["thread"]]))
                    n += 1
            have = {r[0] for r in db.execute("SELECT uid FROM facts")}
            texts = {str(r[0]).casefold() for r in db.execute("SELECT text FROM facts")}
            for uid, f in snap.get("facts", {}).items():
                # the same fact saved on two computers comes once (second audit B7)
                if uid not in have and uid not in gone and str(f["text"]).casefold() not in texts:
                    texts.add(str(f["text"]).casefold())
                    db.execute("INSERT INTO facts(uid, text, at, src) VALUES (?,?,?,?)",
                               (uid, f["text"], f["at"], str(f.get("src") or "")[:60]))
                    n += 1
            have = {r[0] for r in db.execute("SELECT uid FROM reminders")}
            for uid, r in snap.get("reminders", {}).items():
                if uid in have:
                    # an older Lanterna sends no "repeat": the reminder keeps the one it has here
                    n += db.execute("UPDATE reminders SET text=?, due=?, done=?, changed=?, repeat=COALESCE(?, repeat)"
                                    " WHERE uid=? AND changed<?", (r["text"], r["due"], r["done"], r["changed"],
                                                                    r.get("repeat"), uid, r["changed"])).rowcount
                elif uid not in gone:
                    db.execute("INSERT INTO reminders(uid, text, due, done, created, changed, repeat) VALUES (?,?,?,?,?,?,?)",
                               (uid, r["text"], r["due"], r["done"], r["created"], r["changed"], r.get("repeat") or ""))
                    n += 1
            # a repeating reminder that an older Lanterna marked "shown" keeps coming back
            for row in db.execute("SELECT id, due, repeat FROM reminders WHERE done=1 AND repeat!=''").fetchall():
                db.execute("UPDATE reminders SET done=0, due=? WHERE id=?", (next_due(row[1], row[2], time.time()), row[0]))
        return n

    def restore(self, data: dict) -> dict:
        """Brings back from a backup what this database doesn't have: chats (a deleted one comes back as a chat
        again), their messages, memory, reminders, regular tasks and helpers. Nothing here is removed or changed;
        messages taken back on purpose (Retry, Edit) in a chat that is still here stay away. Returns counts."""
        from .roles import ROLES
        out = {"chats": 0, "messages": 0, "facts": 0, "reminders": 0, "tasks": 0, "helpers": 0}
        now = time.time()
        with self._lock, self._db:
            db = self._db
            gone = {r[0] for r in db.execute("SELECT uid FROM deleted")}

            def alias(uid: str) -> str:
                # a deleted thing comes back under a new id that sync doesn't delete again; the same one each time,
                # so restoring the same backup twice adds nothing
                while uid in gone:
                    uid = "re-" + uid
                return uid
            # helpers first, so a chat that comes back gets its helper back too (a helper of the same name that is
            # here already stands for the one in the backup)
            mine = {r[0]: r[1] for r in db.execute("SELECT uid, lc(name) FROM helpers")}
            names = {v: k for k, v in mine.items()}
            hmap: dict[str, str] = {}
            for uid, hp in (data.get("helpers") or {}).items():
                c = clean_helper(hp)
                if not c["name"]:
                    continue
                if alias(uid) in mine or c["name"].lower() in names:
                    hmap[uid] = alias(uid) if alias(uid) in mine else names[c["name"].lower()]
                    continue
                db.execute("INSERT INTO helpers(uid, name, icon, text, examples, created, changed) VALUES (?,?,?,?,?,?,?)",
                           (alias(uid), c["name"], c["icon"], c["text"], "\n".join(c["examples"]),
                            hp.get("created") or now, now))
                hmap[uid] = mine[alias(uid)] = alias(uid)
                names[c["name"].lower()] = alias(uid)
                out["helpers"] += 1
            ids = {r[0]: r[1] for r in db.execute("SELECT uid, id FROM threads")}
            back: dict[str, int] = {}                        # chats made again from the backup
            for uid, t in (data.get("threads") or {}).items():
                if alias(uid) in ids:
                    ids[uid] = ids[alias(uid)]
                    continue
                created = t.get("created") or now
                role = str(t.get("role") or "")
                role = role if role in ROLES else hmap.get(role, "")
                pins = clean_pins(t.get("pins"))
                pins = "" if not pins["notes"] and not pins["files"] else json.dumps(pins, ensure_ascii=False)
                back[uid] = db.execute("INSERT INTO threads(id, uid, title, title_at, created, updated, pinned, pinned_at,"
                                       " folder, folder_at, role, role_at, pins, pins_at) VALUES (" + _NEXT_THREAD + ", ?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                       (alias(uid), str(t.get("title") or ""), t.get("title_at") or 0, created,
                                        created, 1 if t.get("pinned") else 0, t.get("pinned_at") or 0,
                                        str(t.get("folder") or "")[:40], t.get("folder_at") or 0,
                                        role, (t.get("role_at") or now) if role else 0,
                                        pins, (t.get("pins_at") or now) if pins else 0)).lastrowid
                out["chats"] += 1
            have = {r[0] for r in db.execute("SELECT uid FROM messages")}
            for uid, m in sorted((data.get("messages") or {}).items(), key=lambda kv: kv[1].get("at") or 0):
                tid = back.get(m.get("thread")) or ids.get(m.get("thread"))
                if not tid or alias(uid) in have or (uid in gone and m.get("thread") not in back):
                    continue
                if m.get("role") not in ("user", "assistant"):
                    continue
                db.execute("INSERT INTO messages(uid, thread, role, content, model, at) VALUES (?,?,?,?,?,?)",
                           (alias(uid), tid, m["role"], str(m.get("content") or ""),
                            str(m.get("model") or ""), m.get("at") or now))
                db.execute("UPDATE threads SET updated=max(coalesce(updated,0), ?) WHERE id=?", (m.get("at") or now, tid))
                out["messages"] += 1
            have = {r[0] for r in db.execute("SELECT uid FROM facts")}
            texts = {str(r[0]).casefold() for r in db.execute("SELECT text FROM facts")}
            for uid, f in (data.get("facts") or {}).items():
                text = str(f.get("text") or "").strip()
                if not text or alias(uid) in have or text.casefold() in texts:
                    continue
                db.execute("INSERT INTO facts(uid, text, at, src) VALUES (?,?,?,?)",
                           (alias(uid), text, f.get("at") or now, str(f.get("src") or "")[:60]))
                texts.add(text.casefold())
                out["facts"] += 1
            have = {r[0] for r in db.execute("SELECT uid FROM reminders")}
            for uid, r in (data.get("reminders") or {}).items():
                if alias(uid) in have or not r.get("text") or not r.get("due"):
                    continue
                db.execute("INSERT INTO reminders(uid, text, due, done, created, changed, repeat) VALUES (?,?,?,?,?,?,?)",
                           (alias(uid), str(r["text"]), float(r["due"]), int(bool(r.get("done"))),
                            r.get("created") or now, now, r.get("repeat") or ""))
                out["reminders"] += 1
            for row in db.execute("SELECT id, due, repeat FROM reminders WHERE done=1 AND repeat!=''").fetchall():
                db.execute("UPDATE reminders SET done=0, due=? WHERE id=?", (next_due(row[1], row[2], now), row[0]))
            mine = {(r[0], r[1], r[2]) for r in db.execute("SELECT text, every, at FROM tasks")}
            for tk in data.get("tasks") or []:
                k = (str(tk.get("text") or ""), str(tk.get("every") or "day"), str(tk.get("at") or "08:00"))
                if not k[0] or k in mine:
                    continue
                db.execute("INSERT INTO tasks(text, every, at, day, only_if, next, paused, created, name) "
                           "VALUES (?,?,?,?,?,?,?,?,?)", (*k, int(tk.get("day") or 0), str(tk.get("only_if") or ""),
                                                          now + 60, int(bool(tk.get("paused"))), now,
                                                          str(tk.get("name") or "")[:60]))
                mine.add(k)
                out["tasks"] += 1
            if any(out.values()):
                self.changes += 1
        return out

    def close(self) -> None:
        if self._read_db is not None:
            try:
                self._read_db.close()
            except sqlite3.Error:
                pass
        self._db.close()


def _in_shown(raw: str, path: str) -> bool:
    import json
    try:
        data = json.loads(raw)
    except ValueError:
        return False
    items = data.get("shown") if isinstance(data, dict) else None
    return isinstance(items, list) and any(isinstance(x, dict) and x.get("path") == path for x in items)
