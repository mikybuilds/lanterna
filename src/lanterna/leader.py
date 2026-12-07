"""One Lanterna on a computer runs the background jobs.

The window and the terminal app can be open at the same time. Both used to run the reminders, regular tasks, the
morning card, «Lanterna writes first», backups and the phone channels, so a task ran twice, the morning card came twice
and two Telegram readers fought over each message. Now the first one takes an operating-system lock on a file in the
data folder and does them; the other checks every few seconds and takes over when the first one closes (the system
frees the lock even when a program crashes).
"""
from __future__ import annotations

import sys

from .config import data_dir

FILE = "scheduler.lock"


class Leader:
    def __init__(self, name: str = FILE):
        self._name = name
        self._f = None

    def held(self) -> bool:
        """True when this process runs the background jobs (it takes the lock if it is free)."""
        if self._f is not None:
            return True
        try:
            path = data_dir() / self._name
            path.parent.mkdir(parents=True, exist_ok=True)
            f = open(path, "a+b")                     # noqa: SIM115  kept open: the lock lives as long as the file
        except OSError:
            return True                               # can't tell: run the jobs, as before
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            f.close()
            return False
        self._f = f
        return True

    def release(self) -> None:
        f, self._f = self._f, None
        if f is None:
            return
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        f.close()
