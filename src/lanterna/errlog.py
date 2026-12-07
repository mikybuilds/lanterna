"""Lanterna's own record of what went wrong, kept on this computer only: nothing is ever sent anywhere.

logs/lanterna.log in the data folder holds errors with where they happened and the traceback, never the text of a
chat; keys and tokens are masked before a line is written. logs/crash.log gets Python's own dump when the process
dies hard (faulthandler). The files stay small (at most about 1 MB together) and the user can open the folder or
copy a short report from Settings, to see or to attach to a bug report themselves.
"""
from __future__ import annotations

import faulthandler
import logging
import logging.handlers
import platform
import re
import sys
import threading
import time
from pathlib import Path

from . import __version__
from .config import data_dir

MAX_BYTES = 256_000
KEEP = 3
_lock = threading.Lock()
_log: logging.Logger | None = None
_crash = None
_seen: dict[str, float] = {}                       # the same error from a loop goes in once a minute, not every 15 s
SAME_EVERY = 60.0

# what a key, a token or a password-like value looks like: replaced before anything is written
SECRET = re.compile(
    r"(?:sk|gsk|pk|rk)[-_][A-Za-z0-9_-]{16,}"          # OpenAI-style, Groq, others
    r"|AIza[0-9A-Za-z_-]{30,}"                         # Google
    r"|hf_[A-Za-z0-9]{20,}"                            # Hugging Face
    r"|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|xox[abprs]-[A-Za-z0-9-]{10,}"
    r"|\b\d{8,10}:[A-Za-z0-9_-]{35}\b"                  # a Telegram bot token
    r"|(?i:bearer|token|key|password|secret|authorization)[\"']?\s*[:=]\s*[\"']?[^\s\"',;&]{8,}"
    r"|(?i:bearer)\s+[A-Za-z0-9._~+/=-]{12,}"
    r"|ya29\.[A-Za-z0-9._-]{20,}|1//[A-Za-z0-9._-]{20,}"   # Google OAuth access and refresh tokens
)


def mask(text: str) -> str:
    """Keys and tokens out, the user's home folder as ~ and e-mail addresses hidden (bugreport.scrub)."""
    from .bugreport import scrub
    return scrub(SECRET.sub("[hidden]", text or ""))


def folder() -> Path:
    p = data_dir() / "logs"
    p.mkdir(parents=True, exist_ok=True)
    return p


class _Masked(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return mask(super().format(record))


def setup() -> logging.Logger:
    """Open the log once per process (both apps and the command line call it); safe to call again."""
    global _log, _crash
    with _lock:
        if _log is not None:
            return _log
        log = logging.getLogger("lanterna")
        log.setLevel(logging.INFO)
        log.propagate = False
        try:
            h: logging.Handler = logging.handlers.RotatingFileHandler(
                folder() / "lanterna.log", maxBytes=MAX_BYTES, backupCount=KEEP, encoding="utf-8", delay=True)
        except OSError:                                    # a read-only or full disk: Lanterna still runs
            h = logging.NullHandler()
        h.setFormatter(_Masked("%(asctime)s %(levelname)s [%(threadName)s] %(message)s", "%Y-%m-%d %H:%M:%S"))
        log.addHandler(h)
        _log = log
        try:
            p = folder() / "crash.log"
            if p.exists() and p.stat().st_size > MAX_BYTES:
                p.write_text("", encoding="utf-8")
            _crash = open(p, "a", encoding="utf-8")       # noqa: SIM115  kept open: faulthandler writes when it dies
            faulthandler.enable(_crash)
        except (OSError, RuntimeError, ValueError):
            _crash = None
        _hook()
    return log


def _hook() -> None:
    old_sys, old_thread = sys.excepthook, threading.excepthook

    def on_error(kind, value, tb):
        if not issubclass(kind, KeyboardInterrupt):
            _write(logging.ERROR, "uncaught", "", (kind, value, tb))
        old_sys(kind, value, tb)

    def on_thread(args):
        if args.exc_type is not SystemExit:
            name = args.thread.name if args.thread else "?"
            _write(logging.ERROR, f"uncaught in thread {name}", "", (args.exc_type, args.exc_value, args.exc_traceback))
        old_thread(args)

    sys.excepthook, threading.excepthook = on_error, on_thread


def _write(level: int, where: str, text: str, exc_info=None) -> None:
    log = _log or setup()
    key = f"{where}|{text}|{exc_info[0].__name__ if exc_info else ''}|{exc_info[1] if exc_info else ''}"[:300]
    now = time.time()
    with _lock:
        if now - _seen.get(key, 0) < SAME_EVERY:
            return
        _seen[key] = now
        if len(_seen) > 500:
            for k in sorted(_seen, key=_seen.get)[:250]:
                _seen.pop(k, None)
    try:
        log.log(level, "%s%s", where, f": {text}" if text else "", exc_info=exc_info)
    except Exception:                                      # noqa: BLE001  the log must never break Lanterna
        pass


def error(where: str, exc: BaseException | None = None, text: str = "") -> None:
    """An error Lanterna caught and lived through: where, a short note, the traceback when there is one."""
    info = (type(exc), exc, exc.__traceback__) if exc is not None else None
    _write(logging.ERROR, where, text or (str(exc)[:300] if exc is not None and not info else ""), info)


def warn(where: str, text: str) -> None:
    """Something worth knowing later (a model that stopped answering, a sync that failed): no traceback."""
    _write(logging.WARNING, where, text[:500])


def info(where: str, text: str) -> None:
    _write(logging.INFO, where, text[:500])


def tail(lines: int = 150) -> str:
    """The newest lines of the log (the current file, then the one before when it was just rotated)."""
    out: list[str] = []
    for p in (folder() / "lanterna.log.1", folder() / "lanterna.log"):
        try:
            out += p.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            pass
    return "\n".join(out[-lines:])


def errors_since(seconds: float) -> list[str]:
    """Error lines of the last `seconds` (first line of each), newest last: for the help and the doctor."""
    since = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - seconds))
    return [x for x in tail(2000).splitlines() if x[:19] >= since and " ERROR " in x[:30]]


def report(lines: int = 120) -> str:
    """A short text to copy into a bug report: the version, the system and the newest lines, keys masked."""
    frozen = "installed app" if getattr(sys, "frozen", False) else "Python package"
    head = (f"Lanterna {__version__} ({frozen}), {platform.system()} {platform.release()} {platform.machine()}, "
            f"Python {platform.python_version()}")
    body = mask(tail(lines)) or "(the log is empty: nothing went wrong yet)"
    return f"{head}\n\n{body}\n"
