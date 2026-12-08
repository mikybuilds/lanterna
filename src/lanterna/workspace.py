"""The working folder: one folder the user picked, where the assistant can look around and (with a confirmation
for every change) create and edit files.

Rules
- Nothing outside the chosen folder: every path is resolved and must stay inside it (no "..", no links out).
- Reading is immediate (the text goes to the model in use). Every change is only *proposed*: the user sees a card
  with what will happen and presses Confirm. Nothing is ever deleted; a replaced file is backed up first.
- Files that Windows would run on a double click (.exe, .bat, .ps1, …) are never written.
"""
from __future__ import annotations

import datetime as dt
import os
import shutil
import threading
import time
import uuid
from codecs import BOM_UTF8
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from . import docmake
from .config import data_dir
from .docmake import BOM, DOCS
from .files import DOC_EXT, IMAGE_EXT, FileError, prepare_one

READ_LIMIT = 12000                 # characters of a file given to the model at once
WRITE_LIMIT = 200_000              # characters the assistant may write in one file
LIST_LIMIT = 200
SEARCH_FILES = 3000                # files looked at by one search
SEARCH_BYTES = 2 * 1024 * 1024     # bigger files: only their names are searched
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".idea", ".vs"}
NEVER_WRITE = {".exe", ".dll", ".com", ".bat", ".cmd", ".ps1", ".psm1", ".vbs", ".vbe", ".js", ".jse", ".wsf",
               ".wsh", ".hta", ".lnk", ".scr", ".msi", ".msp", ".pif", ".reg", ".cpl", ".jar", ".url", ".sys",
               # they open a system tool or run code when opened (1.1.12b30, audit A9)
               ".msc", ".library-ms", ".search-ms", ".searchconnector-ms", ".appref-ms", ".theme", ".themepack",
               ".deskthemepack", ".settingcontent-ms", ".chm", ".mst", ".wsc", ".sct", ".ws", ".xll", ".jnlp",
               ".gadget", ".diagcab", ".cab", ".website", ".ade", ".adp", ".mde", ".mda", ".ps1xml", ".psc1",
               ".psd1", ".mof", ".inf", ".scf", ".application", ".msix", ".appx", ".appinstaller", ".iqy", ".slk",
               ".pyw", ".desktop", ".command"}
# files that are not plain text: writing text into them (or after their end) would break them
NOT_TEXT = {".docx", ".doc", ".dotx", ".rtf", ".xlsx", ".xlsm", ".xls", ".pptx", ".ppt", ".odt", ".ods", ".odp",
            ".pdf", ".epub", ".pages", ".numbers", ".key", ".zip", ".7z", ".rar", ".gz", ".tar", ".png", ".jpg",
            ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".heic", ".ico", ".mp3", ".wav", ".ogg", ".flac",
            ".m4a", ".mp4", ".mkv", ".avi", ".mov", ".webm", ".iso", ".db", ".sqlite"}
SHEETS = {".xlsx", ".xlsm", ".xls", ".ods", ".numbers"}
EXPIRE = 30 * 60                   # an unanswered card stops working after this many seconds


class WorkError(Exception):
    pass


def check_text(p: Path, mode: str = "create") -> None:
    """Lanterna writes plain text, and makes new Word and LibreOffice documents of it (docmake). An existing
    document is never changed (its formatting would be lost); a file of another kind (Excel, PDF, a picture) made of
    text wouldn't open, and an existing one would break."""
    ext = p.suffix.lower()
    if ext in DOCS:
        if mode != "create":
            raise WorkError(f"'{p.name}' already exists, and Lanterna doesn't change Word or LibreOffice documents "
                            f"(their formatting would be lost). Nothing was changed. Offer to save the text as a new "
                            f"document, e.g. '{p.stem} (2){p.suffix}', or as '{p.stem}.md'.")
        return
    if ext in NOT_TEXT:
        other = f"'{p.stem}.csv' (a table Excel and LibreOffice open)" if ext in SHEETS else f"'{p.stem}.docx' (Word)"
        raise WorkError(f"'{p.name}' is not a plain text file: a {p.suffix} file made of text wouldn't open (and an "
                        f"existing one would break). Nothing was changed. Offer to save it as {other} or "
                        f"'{p.stem}.md' instead.")


def write_new(q: Path, text: str) -> None:
    """A new file (never over another one): a Word / LibreOffice document is made of the text, a CSV file gets the
    mark Excel needs to read its letters, anything else is the text itself."""
    ext = q.suffix.lower()
    if ext in DOCS:
        with open(q, "xb") as f:
            f.write(docmake.build(ext, text))
        return
    with open(q, "x", encoding="utf-8", newline="") as f:
        f.write(docmake.csv_text(text) if ext == ".csv" else text)


def _head(p: Path) -> bytes:
    try:
        with open(p, "rb") as f:
            return f.read(3)
    except OSError:
        return b""


def _ends_open(p: Path) -> bool:
    """The file has text and its last line doesn't end yet (adding to it starts a new line first)."""
    try:
        with open(p, "rb") as f:
            f.seek(0, os.SEEK_END)
            if not f.tell():
                return False
            f.seek(-1, os.SEEK_END)
            return f.read(1) not in (b"\n", b"\r")
    except OSError:
        return False


def too_broad(p: Path) -> str:
    """Why this folder can't be the working folder ("" = fine): a whole disk, the home folder or system folders."""
    p = p.resolve()
    if p.parent == p:
        return "a whole disk"
    home = Path.home().resolve()
    if p == home:
        return "the whole home folder"
    blocked = [Path(os.environ[v]).resolve() for v in ("WINDIR", "PROGRAMFILES", "PROGRAMFILES(X86)", "PROGRAMDATA",
                                                       "APPDATA", "LOCALAPPDATA") if os.environ.get(v)]
    blocked += [Path(x) for x in ("/etc", "/usr", "/bin", "/sbin", "/boot", "/sys", "/proc", "/var", "/lib")]
    blocked += [home / ".ssh", home / ".config", home / ".local", home / ".gnupg"]
    for b in blocked:
        try:
            if p == b or p.is_relative_to(b):
                return "a system folder"
        except (OSError, ValueError):
            continue
    try:
        if p == data_dir().resolve() or p.is_relative_to(data_dir().resolve()):
            return "Lanterna's own data folder"
    except OSError:
        pass
    return ""


# ---------------------------------------------------------------- confirmations
@dataclass
class Action:
    id: str
    kind: str                                  # write_new | write_replace | write_append | mkdir | move | drive_folder | drive_upload | mail_*
    details: dict
    run: Callable[[], str]
    tid: int = 0
    created: float = field(default_factory=time.time)
    state: str = "pending"                     # pending | done | cancelled | failed | expired
    result: str = ""
    ttl: float = EXPIRE                        # an unanswered card stops working after this many seconds
    undo: dict | None = None                   # what Undo needs, set by the change itself (see Actions.note_undo)

    def card(self) -> dict:
        return {"id": self.id, "kind": self.kind, "details": self.details, "state": self.state, "result": self.result}


# Changes Lanterna may make without a card while the user let it act on its own in a chat (see Actions.auto):
# only ones that stay on this computer and can be undone (files go to the Recycle Bin, never deleted for good;
# old settings are kept), plus installing and updating programs from the official catalog. Removing programs,
# mail, GitHub, Google Drive and outside tools always ask.
AUTO_KINDS = {"write_new", "write_append", "write_replace", "mkdir", "move",
              "pc_write", "pc_sort", "pc_move", "pc_rename", "pc_mkdir", "pc_trash",
              "sys_theme", "sys_power", "sys_startup", "sys_look", "app_install", "app_upgrade",
              # fixes that can be undone (not Steam's check of files, not clearing print jobs, not a restart of
              # the sound service: it stops the sound of a call or a game for a moment)
              "fix_rename", "fix_setting", "fix_aside", "fix_cache", "fix_dns", "fix_proxy", "fix_printer",
              "fix_sound", "fix_unmute"}
AUTO_MAX_MIN = 120
# In the "semi" mode these still show a card: an installer runs someone else's code, nothing to undo (1.1.12b30, audit
# A10). They go without a card only where the user let Lanterna act on its own in that chat, or in "full".
SEMI_ASKS = {"app_install", "app_upgrade"}
KEEP_DONE = 24 * 3600          # answered cards stay this long (their state on screen), then they leave memory
# The mode the user chose for changes on this computer (Settings → Computer): "ask" = a card for every change
# (unless they let Lanterna act on its own in a chat for a while), "semi" = the changes above happen without a card,
# "full" = no cards at all. Cards that are the user's own choice (letting Lanterna act on its own) always show.
PC_MODES = ("ask", "semi", "full")
NEVER_AUTO = {"auto_on"}


class Actions:
    """Changes waiting for the user's OK. The chat that proposed them gets a card (see bind)."""

    def __init__(self):
        self.items: dict[str, Action] = {}
        self._local = threading.local()
        self._lock = threading.Lock()
        self.auto: dict[int, float] = {}               # chat → until when Lanterna acts on its own there
        self.on_auto: Callable[[Action], dict] | None = None   # runs an allowed change at once (set by the app)
        self.mode: Callable[[], str] = lambda: "ask"            # the user's mode for changes (set by the app)

    def auto_left(self, tid: int) -> int:
        """Seconds left of acting on its own in this chat (0 = off)."""
        left = int(self.auto.get(int(tid or 0), 0) - time.time())
        if left <= 0:
            self.auto.pop(int(tid or 0), None)
        return max(0, left)

    def auto_start(self, tid: int, minutes: int) -> None:
        if tid:
            self.auto[int(tid)] = time.time() + max(1, min(AUTO_MAX_MIN, int(minutes))) * 60

    def auto_stop(self, tid: int) -> None:
        self.auto.pop(int(tid or 0), None)

    def runs_alone(self, kind: str, tid: int) -> str:
        """Why this change may happen without a card now: "chat" (the user let Lanterna act on its own in this chat),
        "mode" (the mode in Settings allows it) or "" (a card first). Changes in Chrome ask in their own way."""
        if not tid or kind.startswith("browser_") or kind in NEVER_AUTO or not getattr(self._local, "alone", True):
            return ""
        mode = self.mode()
        if kind in AUTO_KINDS and self.auto_left(tid):
            return "chat"
        if mode == "full" or mode == "semi" and kind in AUTO_KINDS and kind not in SEMI_ASKS:
            return "mode"
        return ""

    def take_auto(self) -> list[Action]:
        """The changes this thread just made on its own (the tool's answer says so instead of "waiting")."""
        ran = getattr(self._local, "auto_ran", [])
        self._local.auto_ran = []
        return ran

    def bind(self, sink: list | None, tid: int = 0, alone: bool = True) -> None:
        """Cards proposed in this thread go to `sink` (the reply being streamed). alone=False: every change waits
        for a card whatever the mode (Lanterna's own suggestions, like the weekly tidy-up, nobody asked for)."""
        self._local.sink, self._local.tid, self._local.alone = sink, tid, alone

    def propose(self, kind: str, details: dict, run: Callable[[], str]) -> Action:
        a = Action(uuid.uuid4().hex[:12], kind, details, run, getattr(self._local, "tid", 0))
        now = time.time()
        with self._lock:
            for k, old in list(self.items.items()):     # answered or long expired: no need to keep them (audit A12)
                if old.state not in ("pending", "running") and now - old.created > KEEP_DONE or \
                        old.state == "pending" and now - old.created > old.ttl + KEEP_DONE:
                    del self.items[k]
            self.items[a.id] = a
        extra = {}
        # details["ask"]: this one always waits for a card (e.g. a lot to the Recycle Bin)
        why = self.runs_alone(kind, a.tid) if self.on_auto and not details.get("ask") else ""
        if why and getattr(self._local, "sink", None) is not None:     # only inside a reply, never on Undo
            a.details["auto"] = True
            a.details["auto_by"] = why
            extra = self.on_auto(a) or {}
            self._local.auto_ran = getattr(self._local, "auto_ran", []) + [a]
        sink = getattr(self._local, "sink", None)
        if sink is not None:
            sink.append({**a.card(), **extra})
        return a

    def tid(self) -> int:
        """The chat whose reply (or confirmation) is running in this thread; 0 = none."""
        return getattr(self._local, "tid", 0)

    def get(self, aid: str) -> Action | None:
        a = self.items.get(str(aid))
        if a and a.state == "pending" and time.time() - a.created > a.ttl:
            a.state = "expired"
        return a

    def confirm(self, aid: str) -> Action | None:
        with self._lock:
            a = self.get(aid)
            if not a or a.state != "pending":
                return a
            a.state = "running"
        before = self.tid()
        self._local.tid = a.tid                      # the change runs in the folder of the chat that proposed it
        self._local.current = a
        try:
            a.result, a.state = a.run(), "done"
        except (WorkError, FileError, OSError) as e:
            a.result, a.state = str(e), "failed"
        except Exception as e:                       # noqa: BLE001  (Drive errors etc.)
            a.result, a.state = f"{e.__class__.__name__}: {e}", "failed"
        finally:
            self._local.tid = before
            self._local.current = None
        return a

    def note_undo(self, undo: dict) -> None:
        """Called by a change while it runs: how to undo it (kept in the history)."""
        a = getattr(self._local, "current", None)
        if a is not None:
            a.undo = undo

    def run_now(self, propose: Callable[[], object]) -> Action | None:
        """Undo of an earlier change: propose it the usual way (same checks), then run it at once."""
        before = (getattr(self._local, "sink", None), self.tid())
        sink: list = []
        self.bind(sink, 0)
        try:
            propose()
        finally:
            self.bind(*before)
        return self.confirm(sink[-1]["id"]) if sink else None

    def cancel(self, aid: str) -> Action | None:
        a = self.get(aid)
        if a and a.state == "pending":
            a.state = "cancelled"
        return a


WAITING = ("Prepared. Nothing has been changed yet: the user now sees a card with this change and a Confirm button. "
           "Tell them in one short sentence what will happen when they confirm (future tense: 'it will be created', "
           "'it will switch'). Do NOT start with 'Done', 'I did it', 'Зробив', 'Готово', 'Fatto' — it hasn't "
           "happened yet.")


# ---------------------------------------------------------------- the folder
class Workspace:
    def __init__(self, folder: Callable[[], str], actions: Actions):
        self._folder, self.actions = folder, actions

    def root(self) -> Path | None:
        f = (self._folder() or "").strip()
        if not f:
            return None
        p = Path(f).expanduser()
        return p.resolve() if p.is_dir() else None

    def _root(self) -> Path:
        r = self.root()
        if r is None:
            raise WorkError("No working folder is chosen (Settings → Working folder), or it no longer exists.")
        return r

    def path(self, rel: str) -> Path:
        """A path inside the folder, or WorkError."""
        root = self._root()
        rel = str(rel or "").strip().replace("\\", "/")
        if rel in ("", ".", "/"):
            return root
        p = (root / rel.lstrip("/")).resolve()
        if p != root and not p.is_relative_to(root):
            raise WorkError(f"'{rel}' is outside the working folder; only files inside it can be used.")
        return p

    def rel(self, p: Path) -> str:
        r = p.relative_to(self._root()).as_posix()
        return r or "."

    # -- reading (immediate)
    def list(self, path: str = "") -> str:
        d = self.path(path)
        if not d.is_dir():
            raise WorkError(f"'{path}' is not a folder.")
        items = sorted(d.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
        lines = []
        for x in items[:LIST_LIMIT]:
            try:
                st = x.stat()
            except OSError:
                continue
            when = dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")
            lines.append(f"📁 {x.name}/" if x.is_dir() else f"📄 {x.name}  ({_size(st.st_size)}, {when})")
        more = f"\n… and {len(items) - LIST_LIMIT} more" if len(items) > LIST_LIMIT else ""
        return f"Folder '{self.rel(d)}' ({len(items)} items):\n" + ("\n".join(lines) or "(empty)") + more

    def search(self, text: str) -> str:
        q = str(text or "").strip().lower()
        if not q:
            raise WorkError("Say what to look for.")
        root, hits, seen = self._root(), [], 0
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
            for name in files:
                seen += 1
                if seen > SEARCH_FILES or len(hits) >= 30:
                    break
                p = Path(dirpath) / name
                if q in name.lower():
                    hits.append(f"📄 {self.rel(p)} (name)")
                    continue
                try:
                    if p.suffix.lower() in IMAGE_EXT or p.stat().st_size > SEARCH_BYTES:
                        continue
                    if p.suffix.lower() in DOC_EXT:
                        body = prepare_one(name, p.read_bytes())[0]
                    else:
                        body = p.read_text(encoding="utf-8", errors="ignore")
                except (OSError, FileError):
                    continue
                i = body.lower().find(q)
                if i >= 0:
                    line = " ".join(body[max(0, i - 60): i + 80].split())
                    hits.append(f"📄 {self.rel(p)}: …{line}…")
        return (f"Found {len(hits)}:\n" + "\n".join(hits)) if hits else f"Nothing with '{text}' in the working folder."

    def read(self, path: str, start: int = 0) -> str:
        p = self.path(path)
        if not p.is_file():
            raise WorkError(f"There is no file '{path}' in the working folder.")
        if p.suffix.lower() in IMAGE_EXT:
            return f"'{self.rel(p)}' is a picture. Ask the user to attach it to the chat to look at it."
        if p.suffix.lower() in DOC_EXT:
            body = prepare_one(p.name, p.read_bytes())[0]
        else:
            body = p.read_bytes()[:WRITE_LIMIT * 4].removeprefix(BOM_UTF8).decode("utf-8", "replace")  # (a CSV's mark)
        start = max(0, int(start or 0))
        part = body[start:start + READ_LIMIT]
        more = (f"\n[… {len(body) - start - READ_LIMIT} more characters: call folder_read again with start="
                f"{start + READ_LIMIT}]") if len(body) > start + READ_LIMIT else ""
        return f"File '{self.rel(p)}':\n{part}{more}"

    # -- changes (proposed, then confirmed by the user)
    def _check_target(self, p: Path) -> None:
        if p.suffix.lower() in NEVER_WRITE:
            raise WorkError(f"Lanterna doesn't create {p.suffix} files: Windows could run them.")
        if p == self._root():
            raise WorkError("Give a file name inside the working folder.")

    def propose_write(self, path: str, text: str, mode: str = "create") -> str:
        p = self.path(path)
        self._check_target(p)
        mode = mode if mode in ("create", "replace", "append") else "create"
        if mode != "create" and not p.exists():
            mode = "create"
        check_text(p, mode)
        text = str(text or "")
        if len(text) > WRITE_LIMIT:
            raise WorkError("That is too long for one file.")
        if p.is_dir():
            raise WorkError(f"'{path}' is a folder.")
        ext = p.suffix.lower()
        if mode == "create" and p.exists():
            raise WorkError(f"'{self.rel(p)}' already exists. " + (
                f"Lanterna doesn't change existing documents: pick another name, e.g. '{p.stem} (2){p.suffix}'."
                if ext in DOCS else "Use mode 'replace' to rewrite it or 'append' to add to it."))
        if ext == ".csv" and mode == "append":
            text = text.lstrip(BOM)                  # the mark belongs only at the very start of the file
        kind = {"create": "write_new", "replace": "write_replace", "append": "write_append"}[mode]
        rel = self.rel(p)

        def run() -> str:
            q = self.path(rel)                       # the folder may have changed since
            self._check_target(q)
            check_text(q, mode)
            backup = ""
            if mode == "create" and q.exists():
                raise WorkError(f"'{rel}' appeared in the meantime; nothing was changed.")
            if mode in ("replace", "append") and q.exists():
                backup = _backup(q)                  # adding to the end can be undone too
            q.parent.mkdir(parents=True, exist_ok=True)
            if mode == "create":
                write_new(q, text)
            elif mode == "replace":
                body = docmake.csv_text(text, _head(q) if q.exists() else None) if ext == ".csv" else text  # keeps the old file's mark
                with open(q, "w", encoding="utf-8", newline="") as f:
                    f.write(body)
            else:
                start = "\n" if _ends_open(q) else ""
                with open(q, "a", encoding="utf-8", newline="") as f:
                    f.write(start + text)
            if mode == "create":
                self.actions.note_undo({"type": "trash", "paths": [str(q)]})
            elif backup:
                self.actions.note_undo({"type": "restore_backup", "path": str(q), "backup": backup})
            return rel + (f" (the old version is saved in {backup})" if backup else "")

        details = {"path": rel, "folder": str(self._root()), "preview": text[:1500], "chars": len(text),
                   "lines": text.count("\n") + 1 if text else 0}
        if ext in DOCS:
            details["doc"] = ext[1:]                 # the card says it becomes a Word / LibreOffice document
        self.actions.propose(kind, details, run)
        return WAITING

    def propose_mkdir(self, path: str) -> str:
        p = self.path(path)
        if p.exists():
            return f"'{self.rel(p)}' already exists."
        rel = self.rel(p)

        def run() -> str:
            q = self.path(rel)
            q.mkdir(parents=True, exist_ok=True)
            self.actions.note_undo({"type": "rmdir", "path": str(q)})
            return rel
        self.actions.propose("mkdir", {"path": rel, "folder": str(self._root())}, run)
        return WAITING

    def propose_move(self, path: str, new_path: str) -> str:
        src, dst = self.path(path), self.path(new_path)
        if not src.exists():
            raise WorkError(f"There is no '{path}' in the working folder.")
        if src == self._root():
            raise WorkError("The working folder itself can't be moved.")
        if dst.exists():
            raise WorkError(f"'{self.rel(dst)}' already exists; choose another name.")
        if src.is_file():
            self._check_target(dst)
        a, b = self.rel(src), self.rel(dst)

        def run() -> str:
            s, d = self.path(a), self.path(b)
            if d.exists():
                raise WorkError(f"'{b}' appeared in the meantime; nothing was moved.")
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(s), str(d))
            self.actions.note_undo({"type": "moves", "moves": [(str(s), str(d))]})
            return f"{a} → {b}"
        self.actions.propose("move", {"path": a, "to": b, "folder": str(self._root())}, run)
        return WAITING


def _size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return str(n)


def _backup(p: Path) -> str:
    """Copies a file about to be replaced into Lanterna's own folder; returns where."""
    d = data_dir() / "file-backups" / time.strftime("%Y-%m-%d")
    d.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%H%M%S")
    dest, n = d / f"{stamp}-{p.name}", 2
    while dest.exists():               # two copies in one second (an Undo right away, two files of one name): both kept
        dest, n = d / f"{stamp}-{n}-{p.name}", n + 1
    shutil.copy2(p, dest)
    return str(dest)


def folder_tools(ws: Workspace) -> list:
    """The tools the model sees while a working folder is chosen."""
    from .tools import Tool, _obj
    if ws.root() is None:
        return []
    s = {"type": "string"}
    where = f"the user's working folder ({ws.root().name})"
    return [
        Tool("folder_list", f"List files and subfolders in {where}. Paths are relative to it; '' is the folder itself.",
             _obj({"path": s}), lambda path="": ws.list(path), "📁"),
        Tool("folder_search", f"Find files in {where} by name or by text inside them.",
             _obj({"text": s}, ["text"]), lambda text: ws.search(text), "🔍"),
        Tool("folder_read", f"Read a file from {where} (text, code, Markdown, CSV, PDF, Word). Long files come in parts: "
             "pass `start` to continue.",
             _obj({"path": s, "start": {"type": "integer"}}, ["path"]), lambda path, start=0: ws.read(path, start), "📖"),
        Tool("folder_write", f"Create or change a file in {where}: plain text (.txt, .md, .csv, code), or a new Word "
             "or LibreOffice document (.docx / .odt: write it in Markdown — # headings, - lists, **bold**, tables — "
             "and it becomes real formatting; an existing document can't be changed). Not Excel or PDF. mode: create "
             "(new file), replace (rewrite), append (add to the end); a copy of the old file is kept, with Undo."
             + docmake.excel_hint() + " Call it directly when the user asks for a file: they get a card with a "
             "Confirm button, so don't ask for permission in text first.",
             _obj({"path": s, "text": s, "mode": {"type": "string", "enum": ["create", "replace", "append"]}},
                  ["path", "text"]),
             lambda path, text, mode="create": ws.propose_write(path, text, mode), "📝"),
        Tool("folder_make", f"Create a subfolder in {where}. The user confirms it on a card (no need to ask first).",
             _obj({"path": s}, ["path"]), lambda path: ws.propose_mkdir(path), "📁"),
        Tool("folder_move", f"Move or rename a file or folder inside {where}. The user confirms it on a card (no need "
             "to ask first).",
             _obj({"path": s, "new_path": s}, ["path", "new_path"]),
             lambda path, new_path: ws.propose_move(path, new_path), "📦"),
    ]
