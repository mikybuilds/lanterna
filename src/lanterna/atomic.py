"""Writing a small file whole or not at all.

A file written in place and cut off half-way (a power cut, a crash, a full disk) is left empty or broken, and the
next start reads garbage: an Undo list that is gone, a mail account that looks unset. Here the new text goes to a
file next to it first, is pushed to the disk, and then takes the old one's place in one step. On Windows the file
can be open in another program for a moment (an antivirus, a backup tool): the step is tried again a few times.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

WAITS = (0.05, 0.2, 0.5, 1.0)


def write_text(path: Path | str, text: str, encoding: str = "utf-8") -> None:
    write_bytes(path, text.encode(encoding))


def write_bytes(path: Path | str, data: bytes) -> None:
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        try:
            os.fsync(f.fileno())
        except OSError:                     # some file systems can't: the replace still keeps it whole
            pass
    for wait in (*WAITS, None):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if wait is None:
                try:
                    tmp.unlink()
                except OSError:
                    pass
                raise
            time.sleep(wait)
