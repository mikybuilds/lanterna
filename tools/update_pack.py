"""After the Windows build: the list of the program's files (for Lanterna's update by files) and the portable zip.

    python tools/update_pack.py dist/Lanterna 1.1.11b17

Writes
- dist/Lanterna/_internal/lanterna-files.json: every file of the program with its SHA-256 and size, inside the
  program (so Setup.exe and the zip carry it, and the next update knows which old files to remove);
- dist/Lanterna-<v>-files.json: the same list, for the release page (the app checks it against the release's checksum);
- dist/Lanterna-<v>-portable-windows.zip: the folder, packed so that the app can take single files out of it over
  HTTP ranges (updates.RemoteZip: plain deflate, forward slashes, no zip64, the same bytes for the same files).
"""
from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

LIST = "_internal/lanterna-files.json"          # updates.FILES_LIST
STAMP = (2020, 1, 1, 0, 0, 0)                   # the same date on every entry: the same files give the same zip


def files_of(folder: Path) -> list[str]:
    return sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()
                  and p.relative_to(folder).as_posix() != LIST and "__pycache__" not in p.parts)


def make_list(folder: Path, version: str) -> bytes:
    out = {}
    for rel in files_of(folder):
        data = (folder / rel).read_bytes()
        out[rel] = {"sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
    return (json.dumps({"version": version, "files": out}, indent=1, sort_keys=True) + "\n").encode("utf-8")


def make_zip(folder: Path, dest: Path) -> None:
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=False) as z:
        for rel in [*files_of(folder), LIST]:
            info = zipfile.ZipInfo(rel, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (folder / rel).read_bytes(), compresslevel=9)


def main(folder: str, version: str) -> int:
    root = Path(folder)
    if not (root / "Lanterna.exe").is_file():
        print(f"no Lanterna.exe in {root}", file=sys.stderr)
        return 1
    listing = make_list(root, version)
    (root / LIST).write_bytes(listing)
    (root.parent / f"Lanterna-{version}-files.json").write_bytes(listing)
    make_zip(root, root.parent / f"Lanterna-{version}-portable-windows.zip")
    n = len(json.loads(listing)["files"])
    print(f"{n} files listed; Lanterna-{version}-files.json and the portable zip written")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
