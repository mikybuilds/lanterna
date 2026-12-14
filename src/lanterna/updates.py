"""Is there a newer Lanterna? Asks the project's public release list when the app starts (can be turned off) and in About.

Sends nothing about the user: a plain GET of the latest release, no IDs, no stats.

On Windows (installed with Setup.exe, or the portable folder) Lanterna updates itself file by file (1.1.11b17):
the release lists every file of the program with its SHA-256 (Lanterna-<v>-files.json, checked against the
release's own checksum), Lanterna compares them with its folder, takes only the files that changed out of the
release's portable zip (HTTP ranges: a few MB instead of the whole program), checks each one, puts them in place
and starts again. No installer and no Windows permission prompt: the program's folder is the user's own. When that
can't be done (an older release, a folder it can't write to), it runs the new installer silently, as before.

A test version (1.1.11b17) is offered test versions too; a release only releases.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from pathlib import Path
from typing import Callable

import httpx

from . import HOMEPAGE, __version__, atomic

# The project page is <host>/<owner>/<repo>; its release list lives on api.<host>.
_REPO = "/".join(HOMEPAGE.rstrip("/").split("/")[-2:])
_API = HOMEPAGE.rstrip("/").replace("//", "//api.", 1).rsplit("/", 2)[0]
_ASSETS = f"{_API}/repos/{_REPO}/releases/assets/"


def _parts(v: str) -> tuple[int, ...]:
    """1.1.6 > 1.1.6b2 > 1.1.6b1 > 1.1.5: a test version (beta) comes before its release."""
    m = re.match(r"\s*v?(\d+)\.(\d+)\.(\d+)\s*(?:[-.]?(?:a|b|beta|rc)\.?(\d+))?", str(v or ""), re.I)
    if m:
        return (int(m.group(1)), int(m.group(2)), int(m.group(3))) + ((0, int(m.group(4))) if m.group(4) else (1, 0))
    return tuple(int(x) for x in re.findall(r"\d+", str(v or ""))[:3]) or (0,)


def newer(latest: str, current: str | None = None) -> bool:
    return _parts(latest) > _parts(__version__ if current is None else current)


def beta(version: str | None = None) -> bool:
    """A test version (1.1.11b17; this copy when None): it is offered test versions too."""
    p = _parts(__version__ if version is None else version)
    return len(p) == 5 and p[3] == 0


def check(transport: httpx.BaseTransport | None = None, tests: bool | None = None) -> dict:
    """{"current", "latest", "newer", "url", "notes", "assets"}; latest is "" when the check failed (offline, not published yet).
    tests: look at test versions too (by default when this is one)."""
    out = {"current": __version__, "latest": "", "newer": False, "url": HOMEPAGE + "/releases/latest", "notes": [], "assets": {}}
    try:
        with httpx.Client(base_url=_API, timeout=6, transport=transport,
                          headers={"Accept": "application/vnd.github+json", "User-Agent": "Lanterna"}) as c:
            if beta() if tests is None else tests:   # the newest of the last releases, test ones too
                r = c.get(f"repos/{_REPO}/releases", params={"per_page": 15})
                got = r.json() if r.status_code == 200 else []
                rows = [x for x in (got if isinstance(got, list) else []) if isinstance(x, dict)
                        and not x.get("draft") and x.get("tag_name")]
                data = max(rows, key=lambda x: _parts(str(x["tag_name"]))) if rows else None
            else:
                r = c.get(f"repos/{_REPO}/releases/latest")
                data = r.json() if r.status_code == 200 else None
        if isinstance(data, dict):
            if str(data.get("html_url") or "").startswith(HOMEPAGE + "/releases/tag/"):
                out["url"] = str(data["html_url"])
            out["latest"] = str(data.get("tag_name", "")).lstrip("v")
            out["newer"] = bool(out["latest"]) and newer(out["latest"])
            out["notes"] = release_notes(str(data.get("body") or ""), out["latest"])
            assets = [a for a in data.get("assets") or [] if isinstance(a, dict) and a.get("name") and a.get("browser_download_url")]
            out["assets"] = {str(a["name"]): str(a["browser_download_url"]) for a in assets}
            # the same files through the API: used when the usual download link fails (it answered 504 for hours
            # on 8 November 2026 while the API served the files fine)
            out["api_assets"] = {str(a["name"]): str(a["url"]) for a in assets if str(a.get("url") or "").startswith(_ASSETS)}
            out["digests"] = {str(a["name"]): str(a["digest"]) for a in assets
                              if str(a.get("digest") or "").startswith("sha256:")}
            out["sizes"] = {str(a["name"]): a["size"] for a in assets if type(a.get("size")) is int}
    except (httpx.HTTPError, ValueError, AttributeError):
        pass
    return out


def _plain(line: str) -> str:
    """A changelog line without Markdown marks (**bold**, `code`, [text](link))."""
    line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line)
    return re.sub(r"\*\*|__|`", "", line).strip()


def release_notes(body: str, version: str, limit: int = 6) -> list[str]:
    """The first few "- " lines of this version's section in the release text (the changelog), as plain text."""
    out, inside = [], False
    for line in body.splitlines():
        if line.startswith("## "):
            if inside:
                break
            inside = bool(version) and line[3:].strip().split(" ")[0] == version
        elif inside and line.startswith("- "):          # the top level only: a nested line belongs to the one above
            out.append(_plain(line[2:]))
    # newest first, a test version's text too (everything not released yet): the update card showed the oldest
    # lines of the part, the pastry-site fixes of b45, when b51 came (a real update, 14.12)
    return out[:limit]


def install_kind() -> str:
    """How this copy was installed, so the update steps fit: installer | portable | pipx | source | pip."""
    if getattr(sys, "frozen", False):
        return "installer" if (Path(sys.executable).parent / "unins000.exe").exists() else "portable"
    if "pipx" in Path(sys.prefix).as_posix().lower():
        return "pipx"
    root = Path(__file__).resolve().parents[2]
    if (root / ".git").exists() and (root / "pyproject.toml").exists():
        return "source"
    return "pip"


SAME_DATA = "Your chats, settings and keys stay as they are."


def how_to(kind: str, latest: str, assets: dict | None = None) -> dict:
    """What to do for this kind of install: steps (English; the caller translates), a command to copy, a download link."""
    assets = assets or {}
    page = HOMEPAGE + "/releases/latest"
    if kind == "installer":
        name = f"Lanterna-Setup-{latest}.exe"
        return {"steps": ["Press Download and save {file}.", "Close Lanterna, then run the file you downloaded.",
                          "If Windows says “Windows protected your PC”, choose More info → Run anyway.", SAME_DATA],
                "file": name, "command": "", "download": assets.get(name, page)}
    if kind == "portable":
        name = f"Lanterna-{latest}-portable-windows.zip"
        return {"steps": ["Press Download and save {file}.", "Close Lanterna, unzip the new folder and use it instead of the old one.",
                          SAME_DATA],
                "file": name, "command": "", "download": assets.get(name, page)}
    if kind == "source":
        return {"steps": ["Close Lanterna.", "In the project folder run:", "Start Lanterna again."],
                "file": "", "command": "git pull && pip install -e .", "download": ""}
    command = "pipx upgrade lanterna" if kind == "pipx" else "pip install --upgrade git+" + HOMEPAGE
    return {"steps": ["Close Lanterna.", "Open a terminal and run:", "Start Lanterna again. " + SAME_DATA],
            "file": "", "command": command, "download": ""}


# ---------------------------------------------------------------- self-update (Windows installer)
UPDATE_DIR = Path(tempfile.gettempdir()) / "lanterna-update"
MAX_SETUP = 300 * 1024 * 1024


def setup_asset(info: dict) -> dict | None:
    """The installer of the latest release with its checksum, or None when it can't be updated automatically."""
    latest = str(info.get("latest") or "")
    name = f"Lanterna-Setup-{latest}.exe"
    url = (info.get("assets") or {}).get(name, "")
    digest = (info.get("digests") or {}).get(name, "")
    if not (latest and info.get("newer") and digest and url.startswith(f"{HOMEPAGE}/releases/download/")):
        return None
    mirror = (info.get("api_assets") or {}).get(name, "")
    return {"version": latest, "name": name, "url": url, "sha256": digest.split(":", 1)[1].lower(),
            **({"mirror": mirror} if mirror.startswith(_ASSETS) else {})}


def cleanup(older_than: float = 60.0) -> None:
    """Removes installers left from an earlier update (only Lanterna's own temporary folder)."""
    try:
        for f in UPDATE_DIR.glob("Lanterna-Setup-*"):
            if time.time() - f.stat().st_mtime > older_than:
                f.unlink(missing_ok=True)
    except OSError:
        pass


def launch_setup(path: Path, lang: str = "en", all_users: bool = False) -> subprocess.Popen:
    """Runs the installer silently over this copy; it closes Lanterna if needed and opens it again when done."""
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    return subprocess.Popen([str(path), *setup_args(lang, all_users)], creationflags=flags, close_fds=True,
                            env=clean_env())


def setup_args(lang: str = "en", all_users: bool = False) -> list[str]:
    """Inno Setup switches: no windows, close the running app, open it again afterwards (RELAUNCH is ours).
    all_users: the copy was installed for all users, so Setup must be too (Windows then asks for permission):
    without it Setup stops at once and installs nothing (exit code 2), as on a PC on 29 November 2026."""
    names = ["VERYSILENT", "SUPPRESSMSGBOXES", "NORESTART", "CLOSEAPPLICATIONS", "RELAUNCH=1",
             "LANG=" + (lang if lang in ("en", "uk", "it") else "en"), *(["ALLUSERS"] if all_users else [])]
    return [chr(47) + n for n in names]


APP_ID = "{6E2B7A51-3C1D-4F7A-9B57-4C8A1E0D2F61}_is1"       # packaging/lanterna.iss AppId, as Windows lists it
_UNINSTALL = r"Software\Microsoft\Windows\CurrentVersion\Uninstall" + "\\" + APP_ID


def _same_dir(a, b) -> bool:
    try:
        return os.path.normcase(os.path.abspath(str(a).rstrip("\\/"))) == os.path.normcase(os.path.abspath(str(b).rstrip("\\/")))
    except (TypeError, ValueError):
        return False


def all_users(app: Path | None = None) -> bool:
    """This copy was installed for all users (Setup run as administrator): Windows lists it under the machine's
    programs, not the user's."""
    app = app or app_dir()
    if not app or sys.platform != "win32":
        return False
    import winreg
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, _UNINSTALL) as k:
                where = winreg.QueryValueEx(k, "InstallLocation")[0]
        except OSError:
            continue
        if _same_dir(where, app):
            return root == winreg.HKEY_LOCAL_MACHINE
    return False


def clean_env() -> dict:
    """The environment for a program Lanterna starts that starts Lanterna again: without what PyInstaller set for
    this copy, so the new one starts as if from the Start menu."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("_PYI_") and k.upper() != "_MEIPASS2"}
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


# ---------------------------------------------------------------- self-update by files (Windows build)
FILES_LIST = "_internal/lanterna-files.json"   # in the program's folder: its files, as the release lists them
STAGE = "_update"                              # <app>/_update: new files before the swap, the old ones after it
MAX_FILES_LIST = 2 * 1024 * 1024
RANGE_GAP = 256 * 1024                         # files closer than this in the zip come in one request
RANGE_MAX = 24 * 1024 * 1024                   # …up to this much at a time


def files_name(version: str) -> str:
    return f"Lanterna-{version}-files.json"


def zip_name(version: str) -> str:
    return f"Lanterna-{version}-portable-windows.zip"


def app_dir() -> Path | None:
    """The program's folder of the Windows build (Setup.exe or portable); None anywhere else."""
    if not getattr(sys, "frozen", False) or sys.platform != "win32":
        return None
    return Path(sys.executable).resolve().parent


def writable(app: Path) -> bool:
    """Lanterna may put files into its own folder (a folder under Program Files would need the administrator)."""
    probe = app / STAGE / "probe.tmp"
    try:
        probe.parent.mkdir(parents=True, exist_ok=True)
        probe.write_bytes(b"")
        probe.unlink()
    except OSError:
        return False
    try:
        probe.parent.rmdir()                       # only when empty (an earlier update's old files stay)
    except OSError:
        pass
    return True


def files_asset(info: dict, app: Path | None = None, can_write: Callable[[Path], bool] = writable) -> dict | None:
    """Update by files: the release's list of files and its zip, or None (an older release without the list,
    no checksum, a folder Lanterna can't write to, not the Windows build)."""
    app = app or app_dir()
    latest = str(info.get("latest") or "")
    if not (app and latest and info.get("newer")):
        return None
    assets, digests, sizes = info.get("assets") or {}, info.get("digests") or {}, info.get("sizes") or {}
    api = info.get("api_assets") or {}
    lst, z = files_name(latest), zip_name(latest)
    base = f"{HOMEPAGE}/releases/download/"
    if not (str(assets.get(lst, "")).startswith(base) and str(assets.get(z, "")).startswith(base)
            and str(digests.get(lst, "")).startswith("sha256:") and int(sizes.get(z) or 0) > 22):
        return None
    if not can_write(app):
        return None

    def mirror(name):
        m = str(api.get(name) or "")
        return {"mirror": m} if m.startswith(_ASSETS) else {}
    return {"version": latest, "files": True, "app": str(app),
            "list": {"name": lst, "url": assets[lst], "sha256": digests[lst].split(":", 1)[1].lower(), **mirror(lst)},
            "zip": {"name": z, "url": assets[z], "size": int(sizes[z]), **mirror(z)}}


def safe_rel(rel) -> bool:
    """A path inside the program's folder, as the list writes it ("_internal/x.dll"): nothing that climbs out."""
    rel = str(rel or "")
    parts = rel.split("/")
    return (bool(rel) and "\\" not in rel and ":" not in rel and not rel.startswith("/")
            and all(p not in ("", ".", "..") for p in parts) and parts[0].casefold() != STAGE
            and rel.casefold() != FILES_LIST.casefold())


def read_list(raw: bytes) -> dict[str, tuple[str, int]]:
    """{path: (sha256, size)} from a files list; anything odd in it makes it unusable."""
    data = json.loads(raw.decode("utf-8"))
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, dict) or not files:
        raise ValueError("an empty list of files")
    out = {}
    for rel, v in files.items():
        sha, size = (v.get("sha256"), v.get("size")) if isinstance(v, dict) else (None, None)
        if not (safe_rel(rel) and isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha)
                and type(size) is int and size >= 0):
            raise ValueError(f"a strange entry in the list of files: {str(rel)[:80]}")
        out[rel] = (sha, size)
    return out


def file_sha(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def plan(app: Path, new: dict[str, tuple[str, int]], old: dict[str, tuple[str, int]] | None = None) -> tuple[list[str], list[str]]:
    """(the files to take from the new version, the old version's files it no longer has). A file already as the
    new version has it is left alone, whatever the old list says."""
    take = []
    for rel, (sha, size) in sorted(new.items()):
        f = app / rel
        try:
            same = f.is_file() and f.stat().st_size == size and file_sha(f) == sha
        except OSError:
            same = False
        if not same:
            take.append(rel)
    gone = sorted(rel for rel in (old or {}) if rel not in new and safe_rel(rel) and (app / rel).is_file())
    return take, gone


def local_list(app: Path) -> dict[str, tuple[str, int]]:
    try:
        return read_list((app / FILES_LIST).read_bytes())
    except (OSError, ValueError):
        return {}


class NoRanges(RuntimeError):
    """The server sends the whole file instead of the part asked for."""


class RemoteZip:
    """The portable zip on the release page, read in parts (HTTP Range): its table of contents, then only the
    files wanted. Plain zip only (stored or deflated, no zip64, no encryption): as tools/update_pack.py writes it."""

    def __init__(self, client: httpx.Client, url: str, size: int, headers: dict | None = None):
        self.c, self.url, self.size, self.headers = client, url, int(size), headers or {}
        self.entries: dict[str, dict] = {}
        self.cd_start = 0

    def get(self, start: int, end: int, on_chunk: Callable[[int], None] | None = None) -> bytes:
        """Bytes start..end (both included)."""
        buf = bytearray()
        try:
            with self.c.stream("GET", self.url, headers={**self.headers, "Range": f"bytes={start}-{end}"}) as r:
                if r.status_code >= 500 or r.status_code == 429:
                    raise _ServerSide(f"download failed: HTTP {r.status_code}")
                if r.status_code == 200:
                    raise NoRanges("the server sends only the whole file")
                if r.status_code != 206:
                    raise RuntimeError(f"download failed: HTTP {r.status_code}")
                for chunk in r.iter_bytes(256 * 1024):
                    buf += chunk
                    if len(buf) > end - start + 1:
                        raise RuntimeError("the server sent more than asked")
                    if on_chunk:
                        on_chunk(len(chunk))
        except httpx.TransportError as e:
            raise _ServerSide(f"download failed: {e.__class__.__name__}") from e
        if len(buf) != end - start + 1:
            raise RuntimeError("the server sent less than asked")
        return bytes(buf)

    def read_toc(self) -> dict[str, dict]:
        start = max(0, self.size - 66 * 1024)              # the end record and, usually, the whole table
        tail = self.get(start, self.size - 1)
        at = tail.rfind(b"PK\x05\x06")
        if at < 0 or len(tail) - at < 22:
            raise RuntimeError("the update archive has no table of contents")
        _, disk, _, _, count, cd_size, cd_off, _ = struct.unpack("<4sHHHHIIH", tail[at:at + 22])
        if disk or cd_off == 0xFFFFFFFF or count == 0xFFFF or cd_off + cd_size > self.size:
            raise RuntimeError("the update archive is of a kind Lanterna doesn't read")
        cd = tail[cd_off - start:cd_off - start + cd_size] if cd_off >= start else self.get(cd_off, cd_off + cd_size - 1)
        entries, i = {}, 0
        for _ in range(count):
            if cd[i:i + 4] != b"PK\x01\x02":
                raise RuntimeError("the update archive's table of contents is damaged")
            (_, _, _, flags, method, _, _, crc, csize, usize, n, m, k, _, _, _, off) = struct.unpack(
                "<4sHHHHHHIIIHHHHHII", cd[i:i + 46])
            raw = cd[i + 46:i + 46 + n]
            name = raw.decode("utf-8" if flags & 0x800 else "cp437").replace("\\", "/")
            if not name.endswith("/"):
                entries[name] = {"off": off, "csize": csize, "usize": usize, "method": method, "crc": crc, "flags": flags}
            i += 46 + n + m + k
        self.entries, self.cd_start = entries, cd_off
        return entries

    def need(self, names: list[str]) -> int:
        """How many bytes the download of the files `names` will be (with the small gaps between neighbours)."""
        return sum(end - start for start, end, _ in self._groups(names))

    def _groups(self, names: list[str]) -> list[list]:
        """[start, end, [(a, b, name)…]]: files close to each other in the zip come in one request."""
        missing = [n for n in names if n not in self.entries]
        if missing:
            raise RuntimeError(f"the update archive lacks {missing[0]}")
        groups: list[list] = []
        for (a, b), n in sorted((self._span(n), n) for n in names):
            if groups and a - groups[-1][1] <= RANGE_GAP and b - groups[-1][0] <= RANGE_MAX:
                groups[-1][1] = max(groups[-1][1], b)
                groups[-1][2].append((a, b, n))
            else:
                groups.append([a, b, [(a, b, n)]])
        return groups

    def _span(self, name: str) -> tuple[int, int]:
        """Where a file's part of the zip starts and where the next part starts."""
        e = self.entries[name]
        nxt = min((x["off"] for x in self.entries.values() if x["off"] > e["off"]), default=self.cd_start)
        return e["off"], nxt

    def fetch(self, names: list[str], on_chunk: Callable[[int], None] | None = None):
        """Yields (name, the file's bytes) for each of `names`, asking for neighbours in one request."""
        for start, end, items in self._groups(names):
            blob = self.get(start, end - 1, on_chunk)
            for a, b, n in items:
                yield n, self._unpack(n, blob[a - start:b - start])

    def _unpack(self, name: str, part: bytes) -> bytes:
        e = self.entries[name]
        if part[:4] != b"PK\x03\x04" or e["flags"] & 0x1:
            raise RuntimeError(f"the update archive is damaged at {name}")
        n, m = struct.unpack("<HH", part[26:30])
        data = part[30 + n + m:30 + n + m + e["csize"]]
        if len(data) != e["csize"]:
            raise RuntimeError(f"the update archive is damaged at {name}")
        if e["method"] == 0:
            out = data
        elif e["method"] == 8:
            d = zlib.decompressobj(-15)
            out = d.decompress(data, e["usize"] + 1) + d.flush()
        else:
            raise RuntimeError(f"the update archive packs {name} in a way Lanterna doesn't read")
        if len(out) != e["usize"] or zlib.crc32(out) & 0xFFFFFFFF != e["crc"]:
            raise RuntimeError(f"the update archive is damaged at {name}")
        return out


JOURNAL = "swap.json"           # <app>/_update/swap.json: how far the last swap got


def swap(app: Path, take: list[str], gone: list[str], files_list: bytes) -> None:
    """Puts the new files (waiting in <app>/_update/new) in place. Each old file is first moved into
    <app>/_update/old (Windows lets a running program's own files be moved, not overwritten), so nothing is lost:
    if one step fails, every file goes back where it was and the old version keeps working."""
    new, old = app / STAGE / "new", app / STAGE / "old"
    done: list[tuple[Path, Path | None, Path | None]] = []      # (place, where the old file went, where the new came from)
    journal = app / STAGE / JOURNAL                 # a power cut in the middle: the old files are not cleaned away
    journal.parent.mkdir(parents=True, exist_ok=True)
    atomic.write_text(journal, json.dumps({"state": "swapping", "take": take, "gone": gone}))
    try:
        for rel in [*take, *gone, FILES_LIST]:
            dest = app / rel
            src = None if rel in gone else new / rel
            if rel == FILES_LIST:
                src = new / rel
                src.parent.mkdir(parents=True, exist_ok=True)
                src.write_bytes(files_list)
            bak = None
            if dest.exists():
                bak = old / rel
                bak.parent.mkdir(parents=True, exist_ok=True)
                os.replace(dest, bak)
            done.append((dest, bak, None))
            if src is not None:
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(src, dest)
                done[-1] = (dest, bak, src)
        atomic.write_text(journal, json.dumps({"state": "done"}))
    except OSError as e:
        for dest, bak, src in reversed(done):
            try:
                if src is not None:
                    os.replace(dest, src)
                if bak is not None:
                    os.replace(bak, dest)
            except OSError:
                pass
        try:
            journal.unlink()                        # everything went back: nothing half-done to keep
        except OSError:
            pass
        raise RuntimeError(f"a file of Lanterna couldn't be replaced ({e.__class__.__name__}): nothing was changed") from e


def note_version(version: str) -> None:
    """Settings → Apps shows the new version (only for an install for this user: the machine's list needs the
    administrator, so an install for all users keeps showing the version Setup put there)."""
    if sys.platform != "win32":
        return
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _UNINSTALL, 0, winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as k:
            if _same_dir(winreg.QueryValueEx(k, "InstallLocation")[0], app_dir() or ""):
                winreg.SetValueEx(k, "DisplayVersion", 0, winreg.REG_SZ, version)
                winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, f"Lanterna {version}")
    except OSError:
        pass


def relaunch(app: Path) -> None:
    """Starts the new Lanterna, which waits until this one has quit (one Lanterna at a time) and opens its window."""
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    subprocess.Popen([str(app / "Lanterna.exe"), "--after-update", str(os.getpid())], creationflags=flags,
                     close_fds=True, cwd=str(app), env=clean_env())


def cleanup_app(app: Path | None = None) -> None:
    """At start: removes <app>/_update, what an earlier update left there (the old files, unfinished downloads).
    Only that folder of Lanterna's own."""
    app = app or app_dir()
    if not app or not (app / STAGE).is_dir():
        return
    try:
        state = json.loads((app / STAGE / JOURNAL).read_text(encoding="utf-8")).get("state")
    except (OSError, ValueError, AttributeError):
        state = None                                # no journal: an older update, or only downloads
    if state == "swapping":                         # it stopped half-way (a power cut): the old files are the only copy
        try:
            from . import errlog
            errlog.warn("update", "an update stopped while replacing files: _update/old is kept; install again")
        except Exception:                           # noqa: BLE001
            pass
        return
    shutil.rmtree(app / STAGE, ignore_errors=True)


def wait_for(pid: int, timeout: float = 30) -> None:
    """--after-update: the old Lanterna quits right after it started this one; wait for that first."""
    if sys.platform != "win32" or pid <= 0:
        return
    import ctypes
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x00100000, False, int(pid))         # SYNCHRONIZE
    if h:
        k.WaitForSingleObject(ctypes.c_void_p(h), int(timeout * 1000))
        k.CloseHandle(ctypes.c_void_p(h))


# ---------------------------------------------------------------- self-update (Linux, installed with pipx)
PIPX_TIMEOUT = 900


def pipx_asset(info: dict, kind: str | None = None, which: Callable[[str], str | None] = shutil.which) -> dict | None:
    """Update now for a pipx install: Lanterna runs pipx itself. None when pipx is not there."""
    kind = kind or install_kind()
    if kind != "pipx" or not info.get("newer") or not info.get("latest") or not which("pipx"):
        return None
    return {"version": str(info["latest"]), "pipx": True}


def run_pipx(args: list[str], timeout: float = PIPX_TIMEOUT) -> tuple[int, str]:
    exe = shutil.which("pipx")
    if not exe:
        return 127, "pipx was not found"
    try:
        r = subprocess.run([exe, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=timeout, start_new_session=True)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "pipx took too long"
    except OSError as e:
        return 126, str(e)


def window_parts() -> tuple[list[str], bool]:
    """What a pipx reinstall keeps for Lanterna's own window on Linux (`lanterna desktop`): the system's PyGObject
    and WebKitGTK (--system-site-packages), and pywebview (to inject again)."""
    if not sys.platform.startswith("linux"):
        return [], False
    try:
        cfg = (Path(sys.prefix) / "pyvenv.cfg").read_text(encoding="utf-8").lower().replace(" ", "")
    except OSError:
        cfg = ""
    import importlib.util
    system = ["--system-site-packages"] if "include-system-site-packages=true" in cfg else []
    return system, importlib.util.find_spec("webview") is not None


def pipx_update(version: str, runner: Callable[[list[str]], tuple[int, str]] = run_pipx,
                keep: tuple[list[str], bool] | None = None) -> str:
    """pipx upgrade; if pipx thinks it is up to date (an install pinned to an old tag), reinstall that release,
    with what the window needs (keep: window_parts(), asked before the reinstall replaces them)."""
    code, out = runner(["upgrade", "lanterna"])
    if code == 0 and "already at latest" not in out.lower():
        return out
    if code not in (0, 1):
        raise RuntimeError(_tail(out) or f"pipx stopped with code {code}")
    system, webview = window_parts() if keep is None else keep
    code, out = runner(["install", "--force", *system, f"git+{HOMEPAGE}@v{version}"])
    if code != 0:
        raise RuntimeError(_tail(out) or f"pipx stopped with code {code}")
    if webview:                                     # (a newer pipx keeps it by itself: then this changes nothing)
        runner(["inject", "lanterna", "pywebview"])
    return out


def _tail(out: str) -> str:
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    return " ".join(lines[-3:])[-300:]


def restart_args() -> list[str]:
    """How to start this Lanterna again after an update: the same command it was started with."""
    exe = sys.argv[0] if sys.argv and sys.argv[0] else ""
    if exe and os.path.isfile(exe) and os.access(exe, os.X_OK) and not exe.endswith(".py"):
        return [exe, *sys.argv[1:]]
    return [sys.executable, "-m", "lanterna.cli", *sys.argv[1:]]


class _ServerSide(RuntimeError):
    """The download failed on the server's side or on the way: worth trying the other address."""


class Updater:
    """phase: idle · checking (which files changed) · downloading · restarting (files: put in place, opening again)
    · installing (Setup.exe) · permission (Setup.exe waits for Windows' permission) · restart (installed, start it
    again yourself) · error. The UI polls status()."""

    BUSY = ("checking", "downloading", "restarting", "installing", "permission")

    def __init__(self, transport: httpx.BaseTransport | None = None,
                 launch: Callable[..., object] = launch_setup, quit_app: Callable[[], None] | None = None,
                 folder: Path | None = None, pipx_runner: Callable[[list[str]], tuple[int, str]] = run_pipx,
                 restart: Callable[[Path], None] = relaunch):
        self.transport, self.launch, self.pipx_runner, self.restart = transport, launch, pipx_runner, restart
        self.quit_app = quit_app or (lambda: os._exit(0))
        self.folder = folder or UPDATE_DIR
        self.phase, self.error, self.done, self.total, self.version = "idle", "", 0, 0, ""
        self.files = 0                            # files: how many of them change
        self._lock = threading.Lock()

    def status(self) -> dict:
        return {"phase": self.phase, "error": self.error, "done": self.done, "total": self.total, "version": self.version,
                "files": self.files}

    def start(self, asset: dict, lang: str = "en", wait: bool = False) -> dict:
        with self._lock:
            if self.phase in self.BUSY:
                return self.status()
            self.phase, self.error, self.done, self.total, self.version = "downloading", "", 0, 0, asset["version"]
        th = threading.Thread(target=self._run, args=(asset, lang), daemon=True)
        th.start()
        if wait:
            th.join()
        return self.status()

    def _run(self, asset: dict, lang: str) -> None:
        if asset.get("pipx"):
            try:
                self.phase = "installing"
                pipx_update(asset["version"], self.pipx_runner)
                self.phase = "restart"
            except Exception as e:                # noqa: BLE001  the old version keeps working
                self.phase, self.error = "error", str(e)[:200] or e.__class__.__name__
            return
        if asset.get("files"):
            self._by_files(asset)
            return
        try:
            path = self.download(asset)
            self.phase = "installing"
            if asset.get("all_users"):
                proc = self.launch(path, lang, all_users=True)
                if isinstance(proc, subprocess.Popen):
                    # Setup itself closes this Lanterna once Windows gave the permission; if it didn't (No, or no
                    # answer), Setup stops with nothing installed and this Lanterna stays open and says so
                    self.phase = "permission"
                    code = proc.wait()
                    if code != 0:
                        raise RuntimeError("Windows didn't give the permission, so nothing was installed" if code == 2
                                           else f"Setup stopped with code {code}")
                self.quit_app()
                return
            self.launch(path, lang)
            time.sleep(1.5)                       # let the UI say "Lanterna will open again"
            self.quit_app()
        except Exception as e:                    # noqa: BLE001  shown in the dialog, the old version keeps working
            self.phase, self.error = "error", str(e)[:200] or e.__class__.__name__

    # ---------------------------------------------------------------- by files
    def _by_files(self, asset: dict) -> None:
        app = Path(asset["app"])
        swapped = False
        try:
            self.phase = "checking"
            raw = self._small(asset["list"])
            new = read_list(raw)
            take, gone = plan(app, new, local_list(app))
            self.files = len(take) + len(gone)
            stage = app / STAGE / "new"
            shutil.rmtree(app / STAGE, ignore_errors=True)
            stage.mkdir(parents=True, exist_ok=True)
            got = self._take(asset["zip"], take, new, stage)
            if got != set(take):
                raise RuntimeError("the update archive lacks some files")
            self.phase = "restarting"
            swap(app, take, gone, raw)
            swapped = True
            note_version(asset["version"])
            self.restart(app)
            time.sleep(0.8)                       # let the UI say "Lanterna opens again"
            self.quit_app()
        except Exception as e:                    # noqa: BLE001  shown in the dialog
            if swapped:                           # the new files are in place: only the start failed
                self.phase, self.error = "restart", ""
                return
            shutil.rmtree(app / STAGE / "new", ignore_errors=True)
            self.phase, self.error = "error", str(e)[:200] or e.__class__.__name__

    def _tries(self, part: dict) -> list[tuple[str, dict]]:
        tries = [(part["url"], {})]
        if str(part.get("mirror") or "").startswith(_ASSETS):
            tries.append((part["mirror"], {"Accept": "application/octet-stream"}))
        return tries

    def _small(self, part: dict) -> bytes:
        """The list of files: small, whole, and it must match the release's checksum."""
        err: Exception | None = None
        for url, extra in self._tries(part):
            try:
                with httpx.Client(timeout=30, follow_redirects=True, transport=self.transport,
                                  headers={"User-Agent": "Lanterna", **extra}) as c:
                    r = c.get(url)
                if r.status_code >= 500 or r.status_code == 429:
                    raise _ServerSide(f"download failed: HTTP {r.status_code}")
                if r.status_code != 200:
                    raise RuntimeError(f"download failed: HTTP {r.status_code}")
                if len(r.content) > MAX_FILES_LIST or hashlib.sha256(r.content).hexdigest() != part["sha256"]:
                    raise RuntimeError("the list of files is damaged (checksum mismatch)")
                return r.content
            except httpx.TransportError as e:
                err = _ServerSide(f"download failed: {e.__class__.__name__}")
            except _ServerSide as e:
                err = e
        raise RuntimeError(str(err))

    def _take(self, part: dict, take: list[str], new: dict, stage: Path) -> set[str]:
        """The changed files out of the zip on the release page, each checked against the list, into `stage`."""
        def keep(name: str, data: bytes) -> None:
            sha, size = new[name]
            if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
                raise RuntimeError(f"a downloaded file is damaged (checksum mismatch): {name}")
            f = stage / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
            got.add(name)

        def tick(n: int) -> None:
            self.done += n

        got: set[str] = set()
        if not take:
            return got
        err: Exception | None = None
        for url, extra in self._tries(part):
            got.clear()
            self.done = self.total = 0
            try:
                with httpx.Client(timeout=60, follow_redirects=True, transport=self.transport,
                                  headers={"User-Agent": "Lanterna"}) as c:
                    z = RemoteZip(c, url, part["size"], extra)
                    try:
                        z.read_toc()
                        self.total = z.need(take)
                        self.phase = "downloading"
                        for name, data in z.fetch(take, tick):
                            keep(name, data)
                    except NoRanges:              # the whole zip, then the files out of it
                        self._whole(c, url, extra, part, take, keep)
                return got
            except _ServerSide as e:
                err = e
        raise RuntimeError(str(err))

    def _whole(self, c: httpx.Client, url: str, extra: dict, part: dict, take: list[str], keep) -> None:
        import zipfile
        self.folder.mkdir(parents=True, exist_ok=True)
        tmp = self.folder / part["name"]
        self.phase, self.done, self.total = "downloading", 0, int(part["size"])
        try:
            with c.stream("GET", url, headers=extra) as r, open(tmp, "wb") as f:
                if r.status_code != 200:
                    raise _ServerSide(f"download failed: HTTP {r.status_code}")
                for chunk in r.iter_bytes(256 * 1024):
                    self.done += len(chunk)
                    if self.done > MAX_SETUP:
                        raise RuntimeError("the file is too big")
                    f.write(chunk)
            with zipfile.ZipFile(tmp) as zf:
                names = {i.filename.replace("\\", "/"): i for i in zf.infolist()}
                for name in take:
                    if name not in names:
                        raise RuntimeError(f"the update archive lacks {name}")
                    keep(name, zf.read(names[name]))
        except httpx.TransportError as e:
            raise _ServerSide(f"download failed: {e.__class__.__name__}") from e
        finally:
            tmp.unlink(missing_ok=True)

    def download(self, asset: dict) -> Path:
        """The usual link first; when GitHub's side fails (5xx, 429, no connection), the same file through the API.
        Either way the file must match the SHA-256 from the release."""
        tries = [(asset["url"], {})]
        if str(asset.get("mirror") or "").startswith(_ASSETS):
            tries.append((asset["mirror"], {"Accept": "application/octet-stream"}))
        err: Exception | None = None
        for url, extra in tries:
            try:
                return self._fetch(asset, url, extra)
            except _ServerSide as e:
                err = e
        raise RuntimeError(str(err))

    def _fetch(self, asset: dict, url: str, extra: dict) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        dest = self.folder / asset["name"]
        part = dest.with_suffix(".part")
        sha = hashlib.sha256()
        self.done = self.total = 0
        try:
            with httpx.Client(timeout=60, follow_redirects=True, transport=self.transport,
                              headers={"User-Agent": "Lanterna", **extra}) as c, c.stream("GET", url) as r:
                if r.status_code >= 500 or r.status_code == 429:
                    raise _ServerSide(f"download failed: HTTP {r.status_code}")
                if r.status_code != 200:
                    raise RuntimeError(f"download failed: HTTP {r.status_code}")
                self.total = int(r.headers.get("content-length") or 0)
                with open(part, "wb") as f:
                    for chunk in r.iter_bytes(256 * 1024):
                        self.done += len(chunk)
                        if self.done > MAX_SETUP:
                            raise RuntimeError("the file is too big")
                        sha.update(chunk)
                        f.write(chunk)
        except httpx.TransportError as e:
            raise _ServerSide(f"download failed: {e.__class__.__name__}") from e
        if sha.hexdigest() != asset["sha256"]:
            part.unlink(missing_ok=True)
            raise RuntimeError("the downloaded file is damaged (checksum mismatch)")
        part.replace(dest)
        return dest
