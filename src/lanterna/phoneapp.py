"""The Lanterna app on the phone: a small web app (phone_app/) that the phone opens and keeps on its home screen.

It talks to Lanterna on this computer through a Cloudflare quick tunnel: cloudflared (a free program from Cloudflare,
no account) gives a random https address that leads to a small server here on 127.0.0.1. Nothing on this computer
listens to the network: cloudflared only goes out. The address changes each time the tunnel starts, so it is also
put in a secret ntfy topic the app reads to find the computer again.

What keeps it safe:
- the phone pairs with a one-time code shown on this computer (15 minutes, 5 tries); the code also names the ntfy
  topic where the app finds this computer while pairing, so nobody else knows where to look;
- each paired phone gets its own long token; only its hash is kept here, and the computer lists the phones and
  removes any of them (Connectors → Lanterna app on the phone). Turning the app off stops the server and the tunnel;
- the phone can only do what the window's chat does: read and write chats, and press a card's Confirm or Cancel.
  Settings, keys, files and connectors are not reachable from it;
- the text goes through Cloudflare (it opens the https there) and the address through ntfy.sh.
"""
from __future__ import annotations

import atexit
import hashlib
import hmac
import json
import mimetypes
import os
import re
import secrets
import socket
import ssl
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit

import httpx

from . import errlog, i18n, phone, qr
from .config import data_dir

APP_DIR = Path(__file__).parent / "phone_app"
DEVICES = "phone-devices.json"
TOPIC_VAULT = "phone-app-topic"            # where the app finds this computer after pairing (an ntfy topic)
PAIR_S, TRIES = 15 * 60, 5
CODE_LEN = 10
TUNNEL_RE = re.compile(r"https:" r"//[a-z0-9-]+\.trycloudflare\.com")   # (split in two: not an address Lanterna opens)
WINGET_ID = "Cloudflare.cloudflared"
DOWNLOAD_PAGE = "https://github.com/cloudflare/cloudflared/releases/latest"   # Cloudflare's own downloads
# the app's own files on a fixed page (tools/phone_app_site.py puts them there), so the address to open on the
# phone stays the same; only the app's files are there: it finds this computer by the code, through ntfy
SITE = "https://mikybuilds.github.io/lanterna/app-test/"
# A new tunnel's name takes a few seconds to be known everywhere, and a resolver asked too early remembers "no such
# name" for a minute (the home router too, for every device on it). So Lanterna asks Cloudflare's own DNS directly,
# reaches the tunnel by that address, and shows the QR code a few seconds later: a phone never asks too early.
REACH_S = (8, 90)
DOH = "https://cloudflare-dns.com/dns-query"   # Cloudflare's DNS: the tunnel is Cloudflare's anyway
PID_FILE = "phone-tunnel.pid"              # the cloudflared Lanterna started, so one left behind (an update) is stopped
RETRY_S = (5, 15, 30, 60, 120, 300)        # ntfy.sh is sometimes slow or away a moment: the address is said again
REPOST_S = 6 * 3600                        # ntfy.sh keeps a message 12 hours: the address is said again before that
MAX_BODY = 64_000                # a paired phone may send more: photos and files (MAX_FILES_BODY)
MAX_FILES_BODY = 48_000_000           # four files of 8 MB, as base64
MAX_SEND_FILES = 4
MAX_DEVICES = 10
LOOP_S = 60                                # how often the app looks at its tunnel and its address
RESTART_S = (30, 60, 120, 300, 600)        # cloudflared stopped: started again after these waits (then every 10 min)


class _Unavailable(Exception):
    """The list of paired phones can't be read now: the phone hears 503 (try again), never 401 (unpaired)."""


class _NoChat(Exception):
    """A call about a chat that isn't there (deleted on the computer meanwhile)."""


CALLS = {"hello", "threads", "messages", "send", "poll", "stop", "confirm", "cancel", "search", "rename", "delete",
         "pins", "pin_notes", "pin_file", "pin_delete", "pin_upload", "roles", "set_role", "shown"}
SHOWN_MAX = 8 * 1024 * 1024          # a picture or file under an answer that the phone gets (bytes)
LOG = {"app_on": "Phone app on", "app_off": "Phone app off", "app_paired": "Phone app paired",
       "app_removed": "Phone removed from the app"}

# what the app on the phone says, translated on this computer (served as strings.json)
STRINGS = ["Reconnecting…", "This file is too big for the phone.", "This file is no longer on the computer.", "And {n} more.", "It sends code out of this computer (push, publishing, deploying).",
           "It deletes files.", "It reaches outside the project's folder.",
           "It runs code written right in the command, which can do anything.",
           "Lanterna doesn't know this command well, so it asks once in this chat.", "It overwrites what is already on the server (a forced push), so it asks every time.",
           "It runs a file Lanterna has just written, which you haven't seen yet.", "Connection lost. The answer goes on on the computer: open the chat again in a moment.",
           "Lanterna is still answering in this chat.", "The chat changed on the computer. Here it is as it is now.",
           "Something went wrong on the computer. Try again.", "The answer stopped here.", "Retry",
           "Lanterna", "Type the code from your computer", "Lanterna on the computer: Connectors → Lanterna app on the phone → Turn on.",
           "Pair", "Wrong code. Check it on the computer and try again.", "The code has expired. Make a new one on the computer.",
           "Looking for your computer…", "Can't find your computer. Is it on, with Lanterna running and the phone app turned on?",
           "Try again", "Chats", "New chat", "Message Lanterna", "Send", "Stop", "Confirm", "Cancel", "Done", "Cancelled",
           "Lanterna is thinking…", "Lanterna couldn't answer: {error}", "No chats yet.", "Back",
           "This phone was removed on the computer. Pair it again with a new code.", "Unpair this phone",
           "Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen.",
           "The phone app works while the computer is on and Lanterna is running.", "Too many wrong codes. Make a new one on the computer.",
           # 1.1.12b18: the chat's menu and memory, files, search
           "Search chats", "Nothing found.", "Today", "Yesterday", "More", "Copy", "Copied", "Answer again",
           "Attach a file", "Remove", "The file is too big (up to 8 MB).", "Role", "No role", "Rename chat", "Chat name",
           "Save", "Saved", "Couldn't save. Try again.", "Delete", "Delete chat", "Delete this chat?",
           "It will be deleted on the computer too.", "This chat is gone.", "Write the first message first.",
           "Chat memory", "Notes", "Files", "New file", "File name", "No files yet.", "Add from the phone",
           "Delete this file?",
           "Lanterna keeps here what this chat must not forget: where you are, goals, decisions. It sees this with every message, and you can change it.",
           "Records Lanterna sees with every message, like a training diary or a plan.",
           "It's too long: up to {n} characters.", "A file with this name is already here.",
           "Only text files, documents and PDFs can be kept here.", "There can be up to {n} files here.",
           # 1.1.12b23: files going out from the phone
           "Sending files… {p}%", "Not sent.",
           "Look at it before sending", "changed", "There is no preview for this kind of file."]


def _alphabet_code(n: int = CODE_LEN) -> str:
    return "".join(secrets.choice(phone._ALPHABET) for _ in range(n))


def clean_code(code: str) -> str:
    """What the user typed: any case, with spaces or dashes (the code has no 0/O or 1/I to mix up)."""
    s = re.sub(r"[\s-]+", "", str(code or "")).upper()
    return s if re.fullmatch(f"[{phone._ALPHABET}]{{{CODE_LEN}}}", s) else ""


def pair_topic(code: str) -> str:
    """The ntfy topic where the app finds this computer while pairing: only who has the code can name it."""
    return "lanterna-pair-" + hashlib.sha256(("lanterna-pair:" + code).encode()).hexdigest()[:40]


def error_text(err: dict, lang: str) -> str:
    """Why an answer failed, in the user's words (the window and the terminal app say the same)."""
    k = err.get("kind")
    if k == "rate":
        back = int(err.get("back_in") or 0)
        h, m = back // 3600, max(1, round(back % 3600 / 60))
        when = i18n.t("{h} h {m} min", lang, h=h, m=m) if h else i18n.t("{m} min", lang, m=m)
        msg = (i18n.t("All free models are out of limits for now. The first one is back in about {time}.", lang, time=when)
               if back > 120 else i18n.t("All free models are busy or out of limits. Try again in a minute.", lang))
    elif k == "network":
        msg = i18n.t("No connection. Check your internet.", lang)
    elif k == "auth":
        msg = i18n.t("Add a key in Settings to start.", lang)
    elif k == "empty":
        msg = i18n.t("The model sent no answer. Press Retry or ask in other words.", lang)
    elif k == "vision":
        msg = i18n.t("To understand photos, add a free Gemini key in Settings.", lang)
    elif k in ("timeout", "dropped"):
        msg = i18n.t("The model stopped answering. Retry uses another one.", lang)
    elif k == "file":
        msg = str(err.get("message") or "")
    elif k == "gone":
        msg = ""
    elif k == "bad_request":
        msg = i18n.t("The service didn't take this request (the chat may be too long). Press Retry, or start a new chat.", lang)
    else:
        msg = i18n.t("Something went wrong. Press Retry; if it happens again, send a bug report.", lang)
    if err.get("retry_at"):
        msg += " " + i18n.t("I'll try again by myself at {time} and write here.", lang, time=err["retry_at"])
    return msg


def words() -> dict:
    """The app's words in every language of Lanterna (strings.json, here and on the fixed page)."""
    from . import i18n
    return {lang: {s: i18n.t(s, lang) for s in STRINGS} for lang in i18n.LANGS}


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


_NONCE = re.compile(r"^[A-Za-z0-9_-]{16,128}$")


def ping_proof(token_hash: str, nonce: str, host: str = "") -> str:
    """What only this computer and the phone can work out: the phone keeps the token, Lanterna its hash. The phone
    checks it before it sends its token anywhere, so a stranger's tunnel address (posted to the ntfy topic, say)
    that answers like Lanterna never gets it. host: the address the proof is for (1.1.12b30, audit A4): a stranger
    who passes the phone's question on to the real computer gets a proof for the computer's address, not theirs."""
    msg = "lanterna-ping:" + nonce + ("|" + host.lower() if host else "")
    return hmac.new(token_hash.encode(), msg.encode(), hashlib.sha256).hexdigest()


def ping_answer(app, query: str) -> dict:
    """/api/ping. With ?n=<nonce>: one proof per paired phone (each phone finds its own). "bound": the same, for
    this computer's own tunnel address only (what phone apps since 1.1.12b30 check); "proofs": for older ones."""
    from urllib.parse import parse_qs, urlsplit
    nonce = (parse_qs(query).get("n") or [""])[0]
    out: dict = {"lanterna": 1}
    if _NONCE.match(nonce):
        tunnel = getattr(app, "tunnel", None)
        host = urlsplit(tunnel.url).netloc if tunnel is not None and tunnel.url else ""
        try:
            devices = app.devices()
        except _Unavailable:
            devices = []
        out["proofs"] = [ping_proof(d["hash"], nonce) for d in devices]
        out["bound"] = [ping_proof(d["hash"], nonce, host) for d in devices] if host else []
    return out


# what a card on the phone shows besides its title: the same facts as the window's card (audit A5), so a Confirm on
# the phone is never blind. Plain strings: the phone draws them as text.
_FACT_KEYS = ("name", "place", "site", "target", "keys", "path", "folder", "cmd", "command", "id", "publisher", "source", "version",
              "server", "tool", "url", "to")
FACT_MAX = 300
PREVIEW_MAX = 900
CMD_PREVIEW_MAX = 2000                  # coder.CMD_MAX: a command is shown whole


def _cut(v: str, room: int) -> str:
    """A long fact keeps its start and its end (the dangerous part of a padded command is often last: C8)."""
    if len(v) <= room:
        return v
    head = room * 2 // 3
    return v[:head] + " … " + v[-(room - head - 3):]


def card_facts(d: dict) -> dict:
    facts = []
    for k in _FACT_KEYS:
        v = d.get(k)
        if isinstance(v, (str, int, float)) and str(v).strip() and str(v) not in facts:
            facts.append(_cut(str(v), FACT_MAX))
    files = d.get("files") if isinstance(d.get("files"), list) else d.get("fields")   # Chrome's form: its fields
    shown_files = []
    if isinstance(files, list):
        for f in files[:12]:
            name = f.get("name") or f.get("path") if isinstance(f, dict) else f
            if isinstance(name, str):
                shown_files.append(_cut(name, 160))
    out: dict = {"facts": facts[:8]}
    if shown_files:
        out["files"] = shown_files
        out["count"] = int(d.get("count") or len(files))
    prev = d.get("preview")
    long_cmd = next((str(d[k]) for k in ("cmd", "command") if isinstance(d.get(k), str) and len(d[k]) > FACT_MAX), "")
    if long_cmd and not (isinstance(prev, str) and prev):
        # the whole command, not a cut one: what is confirmed is everything that runs (fourth audit D8)
        out["facts"] = [f for f in out["facts"] if f != _cut(long_cmd, FACT_MAX)]
        out["preview"] = long_cmd[:CMD_PREVIEW_MAX]
        out["more"] = len(long_cmd) > CMD_PREVIEW_MAX
    elif not (isinstance(prev, str) and prev):
        # a script for Chrome or text to type: what will happen is the text itself (third audit C8)
        prev = next((d[k] for k in ("code", "text") if isinstance(d.get(k), str) and d[k]), None)
        if prev is not None:
            out["preview"] = prev[:PREVIEW_MAX]
            out["more"] = len(prev) > PREVIEW_MAX
    elif prev:
        out["preview"] = prev[:PREVIEW_MAX]
        out["more"] = bool(d.get("cut")) or len(prev) > PREVIEW_MAX or (d.get("cut") is None and int(d.get("chars") or 0) > len(prev))
    if "preview" not in out and isinstance(d.get("diff"), str) and d["diff"]:      # a change to code (second audit A5)
        out["facts"].append(f"+{int(d.get('add') or 0)} −{int(d.get('del') or 0)}")
        out["preview"] = d["diff"][:PREVIEW_MAX]
        out["more"] = len(d["diff"]) > PREVIEW_MAX
    if d.get("why"):
        out["why"] = [WHY.get(str(w), str(w)) for w in d["why"]][:4]
    return out


# why a command asks every time (the same words as the computer's card)
WHY = {"publish": "It sends code out of this computer (push, publishing, deploying).", "delete": "It deletes files.",
       "outside": "It reaches outside the project's folder.",
       "inline": "It runs code written right in the command, which can do anything.",
       "unknown": "Lanterna doesn't know this command well, so it asks once in this chat.",
       "fresh": "It runs a file Lanterna has just written, which you haven't seen yet.",
       "force": "It overwrites what is already on the server (a forced push), so it asks every time."}


def card_text(title: str, d: dict, tr) -> str:
    """A card as plain text (Telegram): the title, then the facts, files, why and the text or change itself.
    tr translates a sentence into the app's language."""
    f = card_facts(d)
    lines = ["❔ " + title, *f["facts"]]
    if f.get("files"):
        more = int(f.get("count") or 0) - len(f["files"])
        lines.append(", ".join(f["files"]) + (" " + tr("And {n} more.", n=more) if more > 0 else ""))
    lines += ["⚠ " + tr(w) for w in f.get("why", [])]
    if f.get("preview"):
        lines += ["", f["preview"] + ("\n…" if f.get("more") else "")]
    return "\n".join(lines)[:3800]


class _Bounded(ThreadingHTTPServer):
    """At most SLOTS requests at once (1.1.12b30, audit A13): wrong tokens and pairing codes wait a moment on
    purpose, so many of them at once would otherwise hold a thread each without end. More are closed at once."""
    daemon_threads = True
    SLOTS = 48

    def __init__(self, *a, **k):
        self._slots = threading.BoundedSemaphore(self.SLOTS)
        super().__init__(*a, **k)

    def process_request(self, request, client_address):
        if not self._slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:                                   # the thread never started: give the place back
            self._slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._slots.release()


def find_cloudflared(which: Callable[..., str | None] = shutil.which, env: dict | None = None) -> str:
    """cloudflared's path, or "": on PATH, or where winget's installer puts it (PATH is new only for new programs)."""
    env = env if env is not None else os.environ
    found = which("cloudflared")
    if found:
        return found
    if sys.platform == "win32":
        for base in (env.get("ProgramFiles(x86)"), env.get("ProgramFiles"), env.get("LOCALAPPDATA")):
            for p in (Path(base or "") / "cloudflared" / "cloudflared.exe",
                      Path(base or "") / "Microsoft" / "WinGet" / "Links" / "cloudflared.exe"):
                if base and p.is_file():
                    return str(p)
    else:
        p = Path.home() / ".local" / "bin" / "cloudflared"
        if p.is_file():
            return str(p)
    return ""


def _is_cloudflared(pid: int) -> bool:
    """Whether process `pid` runs now and is a cloudflared."""
    try:
        if sys.platform == "win32":
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"], capture_output=True,
                                 text=True, timeout=10, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
            return out.lower().startswith('"cloudflared')
        out = subprocess.run(["ps", "-p", str(pid), "-o", "comm="], capture_output=True, text=True, timeout=10).stdout
        return Path(out.strip()).name.startswith("cloudflared")
    except (OSError, subprocess.SubprocessError):
        return False


def _end(pid: int) -> None:
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True, timeout=10,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        else:
            os.kill(pid, 15)
    except (OSError, subprocess.SubprocessError):
        pass


class Tunnel:
    """One `cloudflared tunnel --url http://127.0.0.1:<port>`: its https address, or why it stopped. The address
    counts only once it answers from the internet (`reach`), so a phone never gets a name it can't find yet."""

    def __init__(self, exe: str, port: int, on_url: Callable[[str], None] | None = None, popen=subprocess.Popen,
                 reach: Callable[[str], bool] | None = None):
        self.exe, self.port, self.on_url, self.popen, self.reach = exe, port, on_url, popen, reach
        self.proc = None
        self.url, self.state, self.tail, self.found = "", "off", [], ""

    def start(self) -> None:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        self.state, self.url, self.tail, self.found = "starting", "", [], ""
        self.proc = self.popen([self.exe, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{self.port}"],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                               text=True, encoding="utf-8", errors="replace", creationflags=flags)
        threading.Thread(target=self._read, daemon=True, name="cloudflared").start()

    def _read(self) -> None:
        proc = self.proc
        for line in proc.stdout:
            self.tail = (self.tail + [line.rstrip()[:300]])[-15:]
            m = TUNNEL_RE.search(line)
            if m and not self.found and "api.trycloudflare.com" not in m.group(0):
                self.found = m.group(0)
                threading.Thread(target=self._ready, args=(proc, self.found), daemon=True, name="cloudflared-ready").start()
        proc.wait()
        if self.proc is proc and self.state != "off":
            self.state = "error"

    def _ready(self, proc, url: str) -> None:
        first, most = REACH_S
        end = time.time() + most
        time.sleep(first)
        while self.reach and time.time() < end and self.proc is proc and not self.reach(url):
            time.sleep(3)
        if self.proc is proc and proc.poll() is None:      # after the longest wait it is shown anyway
            self.url, self.state = url, "on"
            if self.on_url:
                self.on_url(url)

    def stop(self) -> None:
        proc, self.proc, self.state, self.url, self.found = self.proc, None, "off", "", ""
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                proc.kill()

    def why(self) -> str:
        """The last lines that say what went wrong (cloudflared's own words)."""
        bad = [x for x in self.tail if " ERR " in x or "error" in x.lower() or "failed" in x.lower()]
        return (bad or self.tail or [""])[-1][-200:]


class PhoneApp:
    """Connectors → Lanterna app on the phone: the server, the tunnel, pairing and the paired phones."""

    def __init__(self, api):
        self.reach_transport: httpx.BaseTransport | None = None
        self._qr_for: tuple[str, list[str]] = ("", [])
        self.api = api
        self.srv: ThreadingHTTPServer | None = None
        self.tunnel: Tunnel | None = None
        self.code, self.until, self.wrong = "", 0.0, 0
        self.error = ""
        self.lock = threading.RLock()
        self.ntfy_transport = None                  # tests: a fake ntfy
        self.popen = subprocess.Popen               # tests: a fake cloudflared
        self.which = shutil.which
        self.env: dict | None = None               # tests: where Program Files is
        self._posted = 0.0
        self._said = ""                             # the address ntfy last took for the paired phones
        self._fails = 0                             # tunnel restarts in a row (cloudflared stopped)
        self._next_try = 0.0
        self._items: list[dict] | None = None       # the paired phones, as last read or saved
        self._items_from: Path | None = None
        self._rids: dict[str, tuple[float, dict]] = {}   # a send the phone may repeat: its answer, 10 minutes
        self._timer: threading.Thread | None = None
        self._exit_hook = False

    def _at_exit(self) -> None:
        if self.tunnel:
            self.tunnel.stop()

    @property
    def s(self):
        return self.api.settings

    # ---------------------------------------------------------------- the phones
    def _path(self) -> Path:
        return data_dir() / DEVICES

    def devices(self) -> list[dict]:
        """The paired phones. Read once and then kept: a file that can't be read this moment (another program has it
        open, a disk hiccup) must never look like "no phones", which would answer 401 and unpair them."""
        with self.lock:
            if self._items is not None and self._items_from == self._path():
                return [dict(x) for x in self._items]
            p = self._path()
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
                items = [x for x in d if isinstance(x, dict) and x.get("hash")] if isinstance(d, list) else []
            except FileNotFoundError:
                items = []
            except ValueError as e:                         # damaged for good: the phones pair again
                errlog.warn("phone app", f"{DEVICES} is damaged ({e}): the phones need to pair again")
                items = []
            except OSError as e:                            # locked a moment (another program has it open)
                errlog.warn("phone app", f"{DEVICES} couldn't be read: {e}")
                raise _Unavailable from e
            self._items, self._items_from = items, p
            return [dict(x) for x in items]

    def _save_devices(self, items: list[dict]) -> None:
        with self.lock:
            p = self._path()
            self._items, self._items_from = [dict(x) for x in items], p
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".tmp")
            tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
            for wait in (0.05, 0.2, 0.5, 1.0, 0):          # Windows: the file may be open in another program a moment
                try:
                    os.replace(tmp, p)
                    return
                except PermissionError as e:
                    if not wait:
                        errlog.warn("phone app", f"{DEVICES} couldn't be saved: {e}")
                        return                              # kept in memory; saved with the next change
                    time.sleep(wait)

    def device_for(self, token: str) -> dict | None:
        if not token or len(token) < 30:
            return None
        h = _hash(token)
        return next((d for d in self.devices() if hmac.compare_digest(d["hash"], h)), None)

    def forget(self, did: str) -> dict:
        with self.lock:
            items = self.devices()
            gone = [d for d in items if d.get("id") == did]
            self._save_devices([d for d in items if d.get("id") != did])
        if gone:
            self.api.phone.add_log("app_removed", gone[0].get("name", ""))
        return self.status()

    # ---------------------------------------------------------------- the state
    def topic(self) -> str:
        return phone._vault["get"](TOPIC_VAULT)

    def status(self) -> dict:
        t = self.tunnel
        exe = find_cloudflared(self.which, self.env)
        code = self.code if self.code and time.time() < self.until else ""
        link = self.link(code)
        return {"on": bool(self.srv), "tunnel": t.state if t else "off", "url": t.url if t else "",
                "code": code and f"{code[:5]}-{code[5:]}", "until": self.until if code else 0,
                "devices": [{k: d.get(k) for k in ("id", "name", "added", "seen")} for d in self.devices()],
                "cloudflared": bool(exe), "can_install": not exe and sys.platform == "win32"
                and "winget" in self.api.apps.managers(),
                "error": self.error or (t.why() if t and t.state == "error" else ""),
                "full_mode": self.s.pc_mode == "full" or self.s.code_mode == "full",
                "can_send": bool((self.s.phone == "telegram" and self.s.tg_chat) or self.api.phone.topic()),
                "page": DOWNLOAD_PAGE, "site": SITE, "qr": self._qr(link)}

    def link(self, code: str) -> str:
        """What the QR code on the screen opens: the app with the code after #, so the phone pairs by itself (the
        part after # never goes to the page's server). From the fixed page it also carries the tunnel's name, so the
        phone reaches this computer at once, without ntfy. Only while a code waits and the tunnel is up."""
        tunnel = self.tunnel.url if self.tunnel else ""
        if not (code and tunnel):
            return ""
        code = f"{code[:5]}-{code[5:]}"
        if not SITE:
            return f"{tunnel}#{code}"
        name = tunnel.split("//", 1)[1].split(".", 1)[0]
        return f"{SITE}#{code}&t={name}"

    def _qr(self, link: str) -> list[str]:
        if not link:
            return []
        if self._qr_for[0] != link:
            self._qr_for = (link, qr.rows(link))
        return self._qr_for[1]

    # ---------------------------------------------------------------- on and off
    def install(self) -> dict:
        """Install cloudflared with winget, after the user pressed Install in the window."""
        from .i18n import t
        lang = self.s.lang
        if sys.platform != "win32" or "winget" not in self.api.apps.managers():
            return {"ok": False, "text": t("Install cloudflared from Cloudflare's page first.", lang)}
        a = self.api.actions.run_now(lambda: self.api.apps.propose("install", WINGET_ID, "winget"))
        if not a or a.state != "done":
            return {"ok": False, "text": t("Couldn't do it: {error}", lang, error=(a.result if a else "") or "?")}
        try:
            self.api.history.add(a.kind, a.details, a.result, a.undo)
        except OSError:
            pass
        return {"ok": True, **self.status()}

    def turn_on(self) -> dict:
        with self.lock:
            exe = find_cloudflared(self.which, self.env)
            if not exe:
                return {**self.status(), "ok": False, "error": "cloudflared"}
            if not self.topic():
                phone._vault["set"](TOPIC_VAULT, "lanterna-app-" + secrets.token_hex(16))
            self.error = ""
            if not self.srv:
                self.srv = _Bounded(("127.0.0.1", 0), self._handler())
                threading.Thread(target=self.srv.serve_forever, daemon=True, name="phone-app").start()
            if not self.tunnel or self.tunnel.state in ("off", "error"):
                self._end_left_behind()
                self.tunnel = Tunnel(exe, self.srv.server_address[1], self._on_url, self.popen, self.reach)
                try:
                    self.tunnel.start()
                    self._keep_pid(getattr(self.tunnel.proc, "pid", None))
                except OSError as e:
                    self.tunnel.state, self.error = "error", str(e)[:200]
            if not self.s.phone_app:
                self.s.phone_app = True
                self.s.save()
                self.api.phone.add_log("app_on", "")
            if not self.devices():
                self._new_code()
            self._keep_saying()
            if not self._exit_hook:
                self._exit_hook = True
                atexit.register(self._at_exit)      # cloudflared never outlives Lanterna
        return {"ok": True, **self.status()}

    def reach(self, url: str) -> bool:
        """Whether the tunnel's name is known on the internet and leads here, without asking this computer's own DNS
        (or the router's) about it: they would remember a "no" for a minute, for the phone too."""
        host = urlsplit(url).hostname or ""
        ip = self._public_address(host)
        return bool(ip) and self._ping_at(ip, host)

    def _public_address(self, host: str) -> str:
        try:
            with httpx.Client(timeout=6, transport=self.reach_transport, headers={"User-Agent": "Lanterna"}) as c:
                r = c.get(DOH, params={"name": host, "type": "A"}, headers={"accept": "application/dns-json"}).json()
            return next((a["data"] for a in r.get("Answer") or [] if a.get("type") == 1), "") if r.get("Status") == 0 else ""
        except (httpx.HTTPError, ValueError, AttributeError, KeyError, TypeError):
            return ""

    @staticmethod
    def _ping_at(ip: str, host: str) -> bool:
        """GET /api/ping from the tunnel at that address (TLS for that name), as the phone will."""
        try:
            with socket.create_connection((ip, 443), timeout=8) as raw:
                with ssl.create_default_context().wrap_socket(raw, server_hostname=host) as s:
                    s.sendall(f"GET /api/ping HTTP/1.1\r\nHost: {host}\r\nUser-Agent: Lanterna\r\n"
                              "Connection: close\r\n\r\n".encode())
                    got = b""
                    while len(got) < 8192:
                        part = s.recv(4096)
                        if not part:
                            break
                        got += part
            head, _, body = got.partition(b"\r\n\r\n")
            return head.startswith(b"HTTP/1.1 200") and b'"lanterna": 1' in body
        except (OSError, ssl.SSLError):
            return False

    def _keep_pid(self, pid) -> None:
        try:
            if isinstance(pid, int):
                (data_dir() / PID_FILE).write_text(str(pid), "utf-8")
        except OSError:
            pass

    def _end_left_behind(self) -> None:
        """A cloudflared this Lanterna started before (an update or a crash closed Lanterna without stopping it)."""
        f = data_dir() / PID_FILE
        try:
            pid = int(f.read_text("utf-8").strip())
        except (OSError, ValueError):
            return
        mine = self.tunnel.proc.pid if self.tunnel and self.tunnel.proc and hasattr(self.tunnel.proc, "pid") else None
        if pid != mine and pid != os.getpid() and _is_cloudflared(pid):
            _end(pid)
        try:
            f.unlink()
        except OSError:
            pass

    def turn_off(self) -> dict:
        with self.lock:
            if self.tunnel:
                self.tunnel.stop()
            self.tunnel = None
            try:
                (data_dir() / PID_FILE).unlink()
            except OSError:
                pass
            if self.srv:
                self.srv.shutdown()
                self.srv.server_close()
            self.srv, self.code = None, ""
            if self.s.phone_app:
                self.s.phone_app = False
                self.s.save()
                self.api.phone.add_log("app_off", "")
        return self.status()

    def start(self) -> None:
        """Lanterna starts: the app comes back on if it was on (a new tunnel address; the phones find it in ntfy)."""
        if self.s.phone_app and self.devices():
            threading.Thread(target=self.turn_on, daemon=True, name="phone-app-start").start()

    def new_code(self) -> dict:
        with self.lock:
            self._new_code()
        return self.status()

    def _new_code(self) -> None:
        self.code, self.until, self.wrong = _alphabet_code(), time.time() + PAIR_S, 0
        if self.tunnel and self.tunnel.url:
            self._tell(self.code, self.tunnel.url)

    def send_link(self) -> dict:
        """The address to open on the phone, through Telegram or ntfy when one of them is on (the code isn't sent:
        it is typed from this screen). The fixed page when there is one, else the tunnel's own address."""
        if not (self.tunnel and self.tunnel.url):
            return {"ok": False, "error": "tunnel", **self.status()}
        url = SITE or self.tunnel.url
        ph, sent = self.api.phone, False
        if self.s.phone == "telegram" and self.s.tg_chat:
            try:
                ph.say(url)
                sent = True
            except phone.PhoneError:
                pass
        if not sent and ph.topic():
            sent = ph._ntfy("Lanterna", url, force_text=True)
        return {"ok": sent, "error": "" if sent else "channel", **self.status()}

    # ---------------------------------------------------------------- where the phone finds this computer
    def _on_url(self, url: str) -> None:
        self._posted = time.time()
        self._tell("", url)
        if self.code and time.time() < self.until:
            self._tell(self.code, url)

    def _tell(self, code: str, url: str) -> None:
        """Says the address in ntfy: in the app's own topic (code "") for the paired phones, or in a code's topic for
        the phone pairing with it. When the server doesn't take it, it is said again a little later, while that
        address (and that code) still stand."""
        def topic() -> str:
            if not code:
                return self.topic()
            return pair_topic(code) if code == self.code and time.time() < self.until else ""

        def still() -> bool:
            return bool(self.srv and self.tunnel and self.tunnel.url == url and topic())
        if not topic() or self._say(topic(), url):
            return

        def again() -> None:
            for wait in RETRY_S:
                time.sleep(wait)
                if not still() or self._say(topic(), url):
                    return
        threading.Thread(target=again, daemon=True, name="phone-app-retry").start()

    def _keep_saying(self) -> None:
        if self._timer and self._timer.is_alive():
            return

        def loop():
            while self.srv:
                time.sleep(LOOP_S)
                try:
                    self._watch()
                except Exception as e:                      # noqa: BLE001  the watch never stops
                    errlog.error("phone app watch", e)
        self._timer = threading.Thread(target=loop, daemon=True, name="phone-app-address")
        self._timer.start()

    def _watch(self) -> None:
        """Every minute while the app is on: cloudflared that stopped (no internet at start, a sleep, a crash) is
        started again, a little later each time; the address is said again until ntfy took it, and every few
        hours anyway (ntfy keeps a message 12 hours)."""
        t = self.tunnel
        if not self.srv or not t:
            return
        if t.state == "error":
            if time.time() >= self._next_try:
                self._fails += 1
                self._next_try = time.time() + RESTART_S[min(self._fails, len(RESTART_S)) - 1]
                errlog.warn("phone app", f"cloudflared stopped ({t.why()}): starting it again (try {self._fails})")
                self.turn_on()
            return
        if t.state == "on":
            self._fails = 0
        if t.url and (self._said != t.url and time.time() - self._posted > 300 or time.time() - self._posted > REPOST_S):
            self._posted = time.time()
            self._tell("", t.url)

    def _say(self, topic: str, url: str) -> bool:
        server = self.s.ntfy_server or phone.NTFY_SERVER
        if not topic:
            return False
        try:
            with httpx.Client(timeout=15, transport=self.ntfy_transport, headers={"User-Agent": "Lanterna"}) as c:
                r = c.post(server, json={"topic": topic, "message": url})
            ok = r.status_code < 300
        except httpx.HTTPError:
            ok = False
        if ok and topic == self.topic():
            self._said = url
        elif not ok:
            errlog.warn("phone app", "ntfy didn't take the address")
        return ok

    # ---------------------------------------------------------------- pairing
    def pair(self, code: str, name: str) -> dict:
        with self.lock:
            if not self.code or time.time() >= self.until:
                return {"ok": False, "error": "expired"}
            if self.wrong >= TRIES:
                return {"ok": False, "error": "tries"}
            got = clean_code(code)
            if not got or not hmac.compare_digest(got, self.code):
                self.wrong += 1
                if self.wrong >= TRIES:
                    self.code = ""
                return {"ok": False, "error": "tries" if self.wrong >= TRIES else "code"}
            token = secrets.token_hex(32)
            name = re.sub(r"[^\w .,()+-]", "", str(name or ""))[:40].strip() or "Phone"
            items = self.devices()
            # the same phone pairing again (Safari and the home-screen icon keep separate storage on an iPhone):
            # its old entry, unused for a week, goes; a full list drops the phone unused the longest
            items = [d for d in items if not (d.get("name") == name and time.time() - (d.get("seen") or 0) > 7 * 86400)]
            items.sort(key=lambda d: d.get("seen") or 0)
            items = items[-(MAX_DEVICES - 1):]
            items.append({"id": secrets.token_hex(6), "name": name, "hash": _hash(token), "added": time.time(), "seen": time.time()})
            self._save_devices(items)
            self.code = ""                          # one code, one phone
        self.api.phone.add_log("app_paired", name)
        return {"ok": True, "token": token, "topic": self.topic(), "ntfy": self.s.ntfy_server or phone.NTFY_SERVER}

    def _shown(self, tid: int, args: dict) -> dict:
        """A picture or a file an answer of this chat showed (by the answer's time and the file's number, never by a
        path): {"name", "image", "data": a data URL}; {"error": …} when it is gone or too big."""
        import base64
        import mimetypes
        try:
            at, n = float(args.get("at") or 0), int(args.get("n") or 0)
        except (TypeError, ValueError):
            return {"error": "gone"}
        msg = next((m for m in self.api.messages(tid) if m.get("role") == "assistant" and m.get("at") == at), None)
        items = ((msg or {}).get("sources") or {}).get("shown") or [] if isinstance(msg, dict) else []
        if not 0 <= n < len(items):
            return {"error": "gone"}
        f = Path(items[n]["path"])
        try:
            size = f.stat().st_size
        except OSError:
            return {"error": "gone"}
        if not f.is_file() or size > SHOWN_MAX:
            return {"error": "big" if f.is_file() else "gone"}
        from . import coder
        if coder.secret_file(f.name):
            return {"error": "gone"}
        kind = {".svg": "image/svg+xml"}.get(f.suffix.lower()) or mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        image = bool(items[n].get("image"))
        return {"name": items[n].get("label") or f.name, "image": image,
                "data": f"data:{kind if image else 'application/octet-stream'};base64," + base64.b64encode(f.read_bytes()).decode()}

    # ---------------------------------------------------------------- what the phone may do
    def call(self, device: dict, name: str, args: dict) -> dict:
        try:
            return self._call(device, name, args)
        except _NoChat:
            return {"error": "chat"}

    def _call(self, device: dict, name: str, args: dict) -> dict:
        api, lang = self.api, self.s.lang
        if name == "hello":
            from . import __version__
            return {"lang": lang, "version": __version__, "device": device.get("name", ""),
                    "full_mode": self.status()["full_mode"]}
        if name == "threads":
            return {"threads": [{"id": x["id"], "title": x.get("title") or "", "updated": x.get("updated") or 0,
                                 "pinned": bool(x.get("pinned"))}
                                for x in api.threads()[:80] if x["id"] > 0]}
        if name == "search":
            return {"threads": [{"id": x["id"], "title": x.get("title") or "", "updated": x.get("updated") or 0,
                                 "snippet": str(x.get("snippet") or "")[:200]}
                                for x in api.search_chats(str(args.get("q") or "")[:100]) if x["id"] > 0][:40]}
        if name == "messages":
            tid = self._tid(args)
            running = api.running(tid)
            msgs = [{"role": m["role"], "text": str(m.get("content") or "")[:20000], "at": m.get("at") or 0,
                     **({"files": _files(m)} if m.get("role") == "assistant" and _files(m) else {})}
                    for m in api.messages(tid) if m.get("role") in ("user", "assistant")][-60:]
            pins = api.store.pins(tid)
            return {"messages": msgs, "cards": [self._card(c) for c in api.cards(tid)],
                    "title": (api.store.thread(tid) or {}).get("title") or "",
                    "pins": len(pins["files"]) + (1 if pins["notes"] else 0), "role": self._role_of(tid),
                    "running": running}
        if name == "shown":
            return self._shown(self._tid(args), args)
        if name in ("rename", "delete"):
            tid = self._tid(args)
            if name == "rename":
                title = " ".join(str(args.get("title") or "").split())[:80]
                return {"ok": bool(title) and api.rename_thread(tid, title)}
            self.api.phone.add_log("deleted", (api.store.thread(tid) or {}).get("title") or str(tid))
            return {"ok": api.delete_thread(tid)}
        if name == "pins":
            return api.pins(self._tid(args))
        if name == "pin_notes":
            return api.save_pin_notes(self._tid(args), str(args.get("notes") or ""))
        if name == "pin_file":
            return api.save_pin_file(self._tid(args), str(args.get("name") or ""), str(args.get("text") or ""),
                                     str(args.get("old") or ""))
        if name == "pin_delete":
            return api.delete_pin_file(self._tid(args), str(args.get("name") or ""))
        if name == "pin_upload":
            f = args.get("file") if isinstance(args.get("file"), dict) else {}
            return api.add_pin_file(self._tid(args), {"name": str(f.get("name") or "file"), "data": str(f.get("data") or "")})
        if name == "roles":
            return {"roles": self._roles(), "role": self._role_of(self._tid(args)) if args.get("tid") else ""}
        if name == "set_role":
            r = api.set_chat_role(self._tid(args), str(args.get("role") or ""))
            return {"ok": r.get("ok", False), "role": self._role_of(self._tid(args))}
        if name == "send":
            rid = str(args.get("rid") or "")[:64]
            now = time.time()
            for k, (at, _) in list(self._rids.items()):
                if now - at > 600:
                    self._rids.pop(k, None)
            if rid and rid in self._rids:                   # the same send again (its answer was lost on the way)
                return self._rids[rid][1]
            r = self._send(args)
            if rid and "stream" in r:
                self._rids[rid] = (now, r)
            return r
        if name == "poll":
            p = api.poll(str(args.get("sid") or ""), int(args.get("offset") or 0))
            out = {k: p.get(k) for k in ("text", "offset", "replace", "final", "done", "stopped") if k in p}
            err = p.get("error")
            if err:
                err = err if isinstance(err, dict) else {"kind": "other", "message": str(err)}
                out["kind"] = err.get("kind") or "other"
                out["error"] = error_text(err, self.s.lang)
            out["cards"] = [self._card(c) for c in p.get("cards") or []]
            return out
        if name == "stop":
            return {"ok": api.stop_answer(str(args.get("sid") or ""))}
        if name in ("confirm", "cancel"):
            aid = str(args.get("id") or "")
            r = api.action_confirm(aid) if name == "confirm" else api.action_cancel(aid)
            self.api.phone.add_log("confirmed" if name == "confirm" else "cancelled", r.get("text") or aid)
            return {"state": r.get("state", ""), "text": r.get("text", "")}
        return {"error": "unknown"}

    def _send(self, args: dict) -> dict:
        api = self.api
        text = str(args.get("text") or "").strip()[:8000]
        files = [{"name": str(f.get("name") or "file")[:120], "data": str(f.get("data") or "")}
                 for f in (args.get("files") or [])[:MAX_SEND_FILES] if isinstance(f, dict) and f.get("data")]
        again = bool(args.get("again"))
        if not text and not files and not again:
            return {"error": "empty"}
        tid = int(args.get("tid") or 0)
        if tid <= 0 or not api.store.thread(tid):
            if again:
                return {"error": "chat"}
            tid = api.new_thread()["id"]
        if api.running(tid):
            return {"error": "busy", "tid": tid, "stream": api.running(tid)}
        if again and args.get("last"):
            # "answer again" from a phone that may not see the newest: only when its last message is the last
            last = [m for m in api.messages(tid) if m.get("role") in ("user", "assistant")]
            if not last or abs(float(last[-1].get("at") or 0) - float(args.get("last") or 0)) > 1e-6:
                return {"error": "stale", "tid": tid}
        self.api.phone.add_log("message", (text or ", ".join(f["name"] for f in files) or "↻")[:80])
        r = api.send(tid, text, files=files or None, again=again)
        if not r.get("ok"):
            if r.get("error") == "busy":
                return {"error": "busy", "tid": tid, "stream": r.get("stream", "")}
            return {"error": r.get("error") or "?", "tid": tid,
                    "message": error_text({"kind": r.get("error"), "message": r.get("message") or r.get("error")},
                                          self.s.lang)}
        return {"stream": r["stream"], "tid": tid}

    def _tid(self, args: dict) -> int:
        """The chat a call is about: one of the saved chats (a private chat never reaches the phone)."""
        tid = int(args.get("tid") or 0)
        if tid <= 0 or not self.api.store.thread(tid):
            raise _NoChat
        return tid

    def _roles(self) -> list[dict]:
        from . import i18n
        from .roles import ICONS, ROLES
        lang = self.s.lang
        return ([{"id": rid, "name": i18n.t(name, lang), "icon": icon} for rid, (name, icon, _) in ROLES.items()]
                + [{"id": h["id"], "name": h["name"], "icon": ICONS.get(h["icon"], "👤")} for h in self.api.helpers()])

    def _role_of(self, tid: int) -> str:
        return self.api.chat_role(tid).get("role", "")

    def _card(self, c: dict) -> dict:
        from .app import action_title
        d = c.get("details") or {}
        return {"id": c["id"], "state": c.get("state", "pending"),
                "title": action_title(c["kind"], d, "", self.s.lang), **card_facts(d)}

    def strings(self) -> dict:
        return words()

    # ---------------------------------------------------------------- the server cloudflared leads to
    def _handler(self):
        app = self

        class H(BaseHTTPRequestHandler):
            server_version = "Lanterna"
            sys_version = ""
            timeout = 30                        # a request that stalls after its headers doesn't hold a slot for ever

            def log_message(self, *a):
                pass

            def _send(self, code: int, body: bytes, ctype: str = "application/json", cache: str = "no-store") -> None:
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", cache)
                self.send_header("Access-Control-Allow-Origin", "*")       # a token in a header, never a cookie
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Referrer-Policy", "no-referrer")
                self.end_headers()
                self.wfile.write(body)

            def _json(self, code: int, obj) -> None:
                self._send(code, json.dumps(obj, ensure_ascii=False).encode())

            def do_OPTIONS(self):
                self._send(204, b"")

            def do_GET(self):
                path = self.path.split("?")[0]
                if path == "/api/ping":
                    return self._json(200, ping_answer(app, self.path.partition("?")[2]))
                if path == "/strings.json":
                    return self._json(200, app.strings())
                name = path.lstrip("/") or "index.html"
                f = (APP_DIR / name).resolve()
                if APP_DIR.resolve() not in f.parents or not f.is_file():
                    return self._json(404, {})
                ctype = "application/manifest+json" if f.suffix == ".webmanifest" else \
                    (mimetypes.guess_type(f.name)[0] or "application/octet-stream")
                self._send(200, f.read_bytes(), ctype, "no-cache")

            def do_POST(self):
                parts = self.path.split("?")[0].strip("/").split("/")
                try:                                        # a length below 0 would read to the end, unlimited
                    n = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    n = -1
                if n < 0:
                    return self._json(400, {})
                if n > MAX_BODY:
                    auth = self.headers.get("Authorization") or ""
                    try:
                        big_ok = n <= MAX_FILES_BODY and app.device_for(auth[7:].strip() if auth.startswith("Bearer ") else "")
                    except _Unavailable:
                        return self._json(503, {"error": "busy"})
                    if not big_ok:
                        return self._json(413, {})
                try:
                    args = json.loads(self.rfile.read(n) or b"{}")
                except ValueError:
                    return self._json(400, {})
                if not isinstance(args, dict) or len(parts) != 2 or parts[0] != "api":
                    return self._json(404, {})
                if parts[1] == "pair":
                    r = app.pair(str(args.get("code") or ""), str(args.get("name") or ""))
                    if not r["ok"]:
                        time.sleep(1)                       # guessing is slow
                    return self._json(200 if r["ok"] else 403, r)
                auth = self.headers.get("Authorization") or ""
                try:
                    device = app.device_for(auth[7:].strip() if auth.startswith("Bearer ") else "")
                except _Unavailable:
                    return self._json(503, {"error": "busy"})
                if not device:
                    time.sleep(0.5)
                    return self._json(401, {"error": "token"})
                if parts[1] not in CALLS:
                    return self._json(404, {})
                try:
                    if time.time() - (device.get("seen") or 0) > 300:
                        app._seen(device["id"])
                    return self._json(200, app.call(device, parts[1], args))
                except (ValueError, KeyError, TypeError) as e:
                    return self._json(400, {"error": type(e).__name__})
                except Exception as e:                      # noqa: BLE001  an answer, never a dropped connection
                    errlog.error(f"phone app call {parts[1]}", e)
                    return self._json(500, {"error": "server"})

        return H

    def _seen(self, did: str) -> None:
        with self.lock:
            items = self.devices()
            for d in items:
                if d.get("id") == did:
                    d["seen"] = time.time()
            self._save_devices(items)


def _files(m: dict) -> list[dict]:
    """What an answer showed (chat_show, a screenshot, a QR code, files the coder wrote), for the phone: names only."""
    shown = (m.get("sources") or {}).get("shown") if isinstance(m.get("sources"), dict) else None
    return [{"n": i, "name": str(x.get("label") or "")[:120], "image": bool(x.get("image")),
             **({"caption": str(x["caption"])[:120]} if x.get("caption") else {})}
            for i, x in enumerate(shown or []) if isinstance(x, dict)][:12]
