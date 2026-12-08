"""Lanterna on the phone, through the user's own Telegram bot (or ntfy for notices only) (06.12.2026, the user's choice: «повний чат із картами
+ тг бота», with «Вимикач і журнал на ПК» as the protection).

- The user makes a bot with @BotFather and pastes its token; it stays in the system's secure store.
- Pairing: the PC shows a one-time link t.me/<bot>?start=<code> (15 minutes). Only the chat that opens it is heard
  from then on; every other chat, group or person is ignored without an answer.
- A message from the phone goes to the chat «📱 Telegram» on the PC like a typed one; the answer goes back. A card
  (Confirm / Cancel) comes as two buttons. The modes are the PC's own: in the Automatic mode there are no cards.
- Reminders and Lanterna's own messages can go to the phone too.
- The PC shows that a phone is connected and keeps a log of what came from it; «Disconnect the phone» unpairs it.
- It works only while this PC runs Lanterna: no server of ours. Telegram's servers carry the text (not end-to-end
  encrypted); Lanterna asks them with long polling, so nothing on this PC listens to the internet.
"""
from __future__ import annotations

import json
import re
import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Callable
from urllib.parse import urlsplit

import httpx

from . import keys
from .config import data_dir
from .i18n import t

API = "https://api.telegram.org"
VAULT = "telegram-bot"                       # the bot's token in the system's secure store
TOKEN_RE = re.compile(r"^\d{5,12}:[A-Za-z0-9_-]{30,60}$")
PAIR_S = 15 * 60                             # how long a pairing link works
STALE_S = 15 * 60                            # a message older than this (the PC was off) is not acted on
LONG_POLL = 50                               # seconds Telegram holds a getUpdates request open
CHUNK = 3900                                 # Telegram takes 4096 characters a message
LOG_MAX = 200
TRIES = 5                                    # wrong pairing codes before the codes change
_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"   # no 0/O, 1/I: easy to type from the screen
TYPING_S = 4.5


NTFY_VAULT = "ntfy-topic"                    # the secret ntfy topic in the system's secure store
NTFY_SERVER = "https://ntfy.sh"
NTFY_APPS = {"ios": "https://apps.apple.com/app/ntfy/id1625396347",
             "android": "https://play.google.com/store/apps/details?id=io.heckel.ntfy"}
_TOPIC_RE = re.compile(r"^[A-Za-z0-9_-]{20,64}$")


def _get(name: str) -> str:
    try:
        return keys.get_long(name) or ""
    except Exception:                                         # noqa: BLE001  no system vault
        return ""


def _drop(name: str) -> None:
    try:
        keys.delete_long(name)
    except Exception:                                         # noqa: BLE001
        pass


# the bot's token and the ntfy topic in the system's secure store (tests swap this for a dict)
_vault = {"get": _get, "set": lambda name, v: keys.set_long(name, v), "drop": _drop}


class PhoneError(Exception):
    """kind: token (the token is wrong or revoked) | conflict (another program uses this bot) | network | other.
    The message never holds the token."""

    def __init__(self, kind: str, message: str = ""):
        super().__init__(message or kind)
        self.kind = kind


def clean_token(text: str) -> str:
    text = re.sub(r"\s+", "", str(text or ""))
    return text if TOKEN_RE.match(text) else ""


class Bot:
    """Telegram's Bot API with the token from the vault. Errors never carry the address (it holds the token)."""

    def __init__(self, token: Callable[[], str], transport: httpx.BaseTransport | None = None):
        self._token, self._transport = token, transport

    def call(self, method: str, timeout: float = 20, **params) -> object:
        tok = self._token()
        if not tok:
            raise PhoneError("token", "No bot token.")
        try:
            with httpx.Client(timeout=httpx.Timeout(timeout + 10), transport=self._transport,
                              headers={"User-Agent": "Lanterna"}) as c:
                r = c.post(f"{API}/bot{tok}/{method}", json=params)
        except httpx.HTTPError:
            raise PhoneError("network", "Telegram can't be reached now.") from None
        try:
            data = r.json()
        except ValueError:
            raise PhoneError("other", f"Telegram answered HTTP {r.status_code}.") from None
        if r.status_code in (401, 404):
            raise PhoneError("token", "Telegram doesn't know this token (it was revoked or mistyped).")
        if r.status_code == 409:
            raise PhoneError("conflict", "Another program is using this bot (two computers can't share one bot).")
        if not data.get("ok"):
            desc = str(data.get("description") or f"HTTP {r.status_code}").replace(tok, "…")[:200]
            raise PhoneError("other", desc)
        return data.get("result")


@dataclass
class _Pair:
    code: str = ""                           # in the link t.me/<bot>?start=<code>
    short: str = ""                          # the same, typed by hand: 8 letters and digits
    until: float = 0.0
    wrong: int = 0

    @staticmethod
    def new() -> "_Pair":
        short = "".join(secrets.choice(_ALPHABET) for _ in range(8))
        return _Pair(secrets.token_urlsafe(18), short, time.time() + PAIR_S)

    def open(self) -> bool:
        return bool(self.code) and time.time() <= self.until and self.wrong < TRIES

    def fits(self, text: str) -> bool:
        text = text.strip()
        if text.startswith("/start "):
            return secrets.compare_digest(text[7:].strip(), self.code)
        return secrets.compare_digest(re.sub(r"[\s-]", "", text).upper(), self.short)


def show_short(code: str) -> str:
    return f"{code[:4]}-{code[4:]}" if code else ""


@dataclass
class Phone:
    """The Telegram side of Lanterna. `api` is the app's Api (send, poll, action_confirm, action_cancel, settings,
    store); `bot` talks to Telegram."""
    api: object
    bot: Bot | None = None
    pair: _Pair = field(default_factory=_Pair)
    status_error: str = ""
    ntfy_error: str = ""
    ntfy_transport: httpx.BaseTransport | None = None
    _stop: threading.Event = field(default_factory=threading.Event)
    _thread: threading.Thread | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock)
    _busy: threading.Lock = field(default_factory=threading.Lock)   # one phone message at a time
    _cards: dict = field(default_factory=dict)                     # card id -> Telegram message id
    _workers: list = field(default_factory=list)

    def __post_init__(self):
        if self.bot is None:
            self.bot = Bot(self.token)

    # ---------------------------------------------------------------- state
    @property
    def s(self):
        return self.api.settings

    @staticmethod
    def token() -> str:
        return _vault["get"](VAULT)

    def lang(self) -> str:
        return self.s.lang

    def status(self) -> dict:
        has = bool(self.token())
        return {"on": self.s.phone == "telegram" and has, "bot": self.s.tg_bot if has else "",
                "paired": bool(self.s.tg_chat) and has, "who": self.s.tg_who if self.s.tg_chat else "",
                "since": self.s.tg_since if self.s.tg_chat else 0,
                "link": self._link() if has and not self.s.tg_chat else "", "code": show_short(self.pair.short)
                if has and not self.s.tg_chat else "", "notices": self.s.phone_notices,
                "error": self.status_error, "full_mode": self.s.pc_mode == "full" or self.s.code_mode == "full",
                "log": self.log()[-30:][::-1], "ntfy": self.ntfy_status()}

    def _link(self) -> str:
        if not self.pair.open():
            self.pair = _Pair.new()
        return f"https://t.me/{self.s.tg_bot}?start={self.pair.code}"

    # ---------------------------------------------------------------- the user's buttons on the PC
    def connect(self, token: str) -> dict:
        tok = clean_token(token)
        if not tok:
            return {"ok": False, "error": "token"}
        try:
            me = Bot(lambda: tok, self.bot._transport).call("getMe")
        except PhoneError as e:
            return {"ok": False, "error": e.kind, "message": str(e)}
        if not isinstance(me, dict) or not me.get("is_bot") or not me.get("username"):
            return {"ok": False, "error": "token"}
        try:
            _vault["set"](VAULT, tok)
        except Exception as e:                                # noqa: BLE001
            return {"ok": False, "error": "vault", "message": str(e)[:200]}
        self.s.phone, self.s.tg_bot, self.s.tg_chat, self.s.tg_who, self.s.tg_offset = "telegram", me["username"], 0, "", 0
        self.s.save()
        self.pair = _Pair()
        self.add_log("bot", "@" + me["username"])
        self.start()
        return {"ok": True, **self.status()}

    def unpair(self) -> dict:
        """The switch on the PC: the phone is no longer heard. Pairing again needs a new link from this PC."""
        if self.s.tg_chat:
            self.add_log("unpaired", self.s.tg_who)
        self.s.tg_chat, self.s.tg_who, self.s.tg_since = 0, "", 0
        self.s.save()
        self.pair = _Pair()
        return self.status()

    def remove(self) -> dict:
        self.unpair()
        self.stop()
        _vault["drop"](VAULT)
        self.s.phone, self.s.tg_bot, self.s.tg_offset = "", "", 0
        self.s.save()
        self.add_log("removed", "")
        return self.status()

    def set_notices(self, on: bool) -> dict:
        self.s.phone_notices = bool(on)
        self.s.save()
        return self.status()

    # ---------------------------------------------------------------- the log («журнал на ПК»)
    def _log_path(self):
        return data_dir() / "phone-log.json"

    def log(self) -> list[dict]:
        try:
            return json.loads(self._log_path().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []

    def add_log(self, kind: str, text: str) -> None:
        with self._lock:
            items = self.log()
            items.append({"at": time.time(), "kind": kind, "text": str(text or "")[:160]})
            try:
                from . import atomic
                atomic.write_text(self._log_path(), json.dumps(items[-LOG_MAX:], ensure_ascii=False))
            except OSError:
                pass

    # ---------------------------------------------------------------- the loop
    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        if self.s.phone != "telegram" or not self.token():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _loop(self) -> None:
        wait = 5.0
        while not self._stop.is_set() and self.s.phone == "telegram":
            try:
                self.tick(LONG_POLL)
                self.status_error, wait = "", 5.0
            except PhoneError as e:
                self.status_error = e.kind
                if e.kind == "token":
                    return                                    # a revoked token never comes back by itself
                self._stop.wait(wait)
                wait = min(wait * 2, 120.0)

    def tick(self, timeout: int = 0) -> int:
        """One getUpdates round; returns how many updates came."""
        ups = self.bot.call("getUpdates", timeout=timeout, offset=self.s.tg_offset or None,
                            allowed_updates=["message", "callback_query"]) or []
        for u in ups:
            self.s.tg_offset = max(self.s.tg_offset, int(u.get("update_id", 0)) + 1)
            try:
                if "callback_query" in u:
                    self._on_button(u["callback_query"])
                elif "message" in u:
                    self._on_message(u["message"])
            except PhoneError:
                pass                                          # an answer that didn't go out: the next one may
        if ups:
            self.s.save()
        return len(ups)

    def wait_idle(self, timeout: float = 10) -> None:
        """Tests: until the phone's messages in work are answered."""
        end = time.time() + timeout
        for w in list(self._workers):
            w.join(max(0.0, end - time.time()))

    # ---------------------------------------------------------------- from the phone
    def _mine(self, chat: dict) -> bool:
        return chat.get("type") == "private" and bool(self.s.tg_chat) and chat.get("id") == self.s.tg_chat

    def say(self, text: str, **extra) -> dict | None:
        return self.say_to(self.s.tg_chat, text, **extra) if self.s.tg_chat else None

    def say_to(self, chat: int, text: str, **extra) -> dict | None:
        out = None
        for i in range(0, max(len(text), 1), CHUNK):
            out = self.bot.call("sendMessage", chat_id=chat, text=text[i:i + CHUNK] or "…",
                                **(extra if i + CHUNK >= len(text) else {}))
        return out

    def _on_message(self, m: dict) -> None:
        chat, text = m.get("chat") or {}, str(m.get("text") or "").strip()
        lang = self.lang()
        if not self.s.tg_chat:                               # pairing: only the link or code shown on the PC works
            if chat.get("type") != "private" or not self.pair.open() or not text:
                return
            if text == "/start":
                self.say_to(chat["id"], t("Send the code that Lanterna shows on your computer (Connectors → Telegram).", lang))
                return
            if not self.pair.fits(text):
                self.pair.wrong += 1                          # 5 wrong codes: the codes change on the PC
                return
            who = m.get("from") or {}
            self.s.tg_chat = chat["id"]
            self.s.tg_who = ("@" + who["username"]) if who.get("username") else str(who.get("first_name") or "")[:40]
            self.s.tg_since = time.time()
            self.s.save()
            self.pair = _Pair()
            self.add_log("paired", self.s.tg_who)
            self.say(t("Lanterna on your computer is connected. Write here as in the app: the answers come back "
                       "here, and a card comes with Confirm and Cancel buttons. It works while the computer is on "
                       "and Lanterna is running. /new starts a new chat.", lang))
            return
        if not self._mine(chat):
            return                                            # anyone else: no answer at all
        if time.time() - float(m.get("date") or 0) > STALE_S:
            when = time.strftime("%H:%M", time.localtime(float(m.get("date") or 0)))
            self.say(t("Lanterna was off when you wrote this ({time}). Send it again if it still matters.", lang, time=when))
            return
        if text in ("/new", "/start"):
            self.s.tg_thread = 0
            self.s.save()
            self.say(t("A new chat. Write what you need.", lang))
            return
        if not text:
            self.say(t("Lanterna takes only text from the phone for now.", lang))
            return
        self.add_log("message", text)
        w = threading.Thread(target=self._answer, args=(text,), daemon=True)
        self._workers = [x for x in self._workers if x.is_alive()] + [w]
        w.start()

    def _thread_id(self) -> int:
        th = self.s.tg_thread
        if not th or not self.api.store.thread(th):
            th = self.api.store.new_thread("📱 Telegram")
            self.s.tg_thread = th
            self.s.save()
        return th

    def _answer(self, text: str) -> None:
        with self._busy:
            lang = self.lang()
            try:
                r = self.api.send(self._thread_id(), text)
                if not r.get("ok"):
                    self.say(t("Lanterna couldn't take it: {error}", lang, error=r.get("message") or r.get("error")))
                    return
                sid, seen, typed, p = r["stream"], set(), 0.0, {}
                while True:
                    p = self.api.poll(sid)
                    for c in p.get("cards") or []:
                        if c["id"] not in seen and c.get("state", "pending") == "pending":
                            seen.add(c["id"])
                            self._send_card(c)
                    if p.get("done"):
                        break
                    if time.time() - typed > TYPING_S:
                        typed = time.time()
                        try:
                            self.bot.call("sendChatAction", chat_id=self.s.tg_chat, action="typing")
                        except PhoneError:
                            pass
                    time.sleep(0.3)
                err = p.get("error")
                answer = str(p.get("final") or "").strip()
                if answer:
                    self.say(answer)
                elif err:
                    self.say(t("Lanterna couldn't answer: {error}", lang, error=(err.get("message") if isinstance(err, dict) else err) or "?"))
            except PhoneError:
                pass

    def _send_card(self, c: dict) -> None:
        from .app import action_title
        lang = self.lang()
        from .phoneapp import card_text
        title = action_title(c["kind"], c.get("details") or {}, "", lang)
        self.add_log("card", title)
        # the same facts as on the computer: who gets a mail and its text, the files, the command (second audit A5)
        text = card_text(title, c.get("details") or {}, lambda k, **kw: t(k, lang, **kw))
        msg = self.say(text, reply_markup={"inline_keyboard": [[
            {"text": "✓ " + t("Confirm", lang), "callback_data": "y:" + c["id"]},
            {"text": "✕ " + t("Cancel", lang), "callback_data": "n:" + c["id"]}]]})
        if isinstance(msg, dict):
            self._cards[c["id"]] = msg.get("message_id")

    def _on_button(self, q: dict) -> None:
        msg = q.get("message") or {}
        if not self._mine(msg.get("chat") or {}) or (q.get("from") or {}).get("id") != self.s.tg_chat:
            return
        data = str(q.get("data") or "")
        yes, aid = data[:2] == "y:", data[2:]
        if data[:2] not in ("y:", "n:") or not aid:
            return
        res = self.api.action_confirm(aid) if yes else self.api.action_cancel(aid)
        lang = self.lang()
        state = res.get("state", "")
        word = {"done": "✓ " + t("Done", lang), "cancelled": "✕ " + t("Cancelled", lang),
                "running": "… " + t("Working on it", lang),
                "expired": t("This card is no longer waiting.", lang)}.get(
            state, "⚠ " + t("It didn't work: {why}", lang, why=str(res.get("result") or state)[:300]))
        self.add_log("confirmed" if yes else "cancelled", res.get("text") or aid)
        try:
            self.bot.call("answerCallbackQuery", callback_query_id=q.get("id"))
            if msg.get("message_id"):
                self.bot.call("editMessageText", chat_id=self.s.tg_chat, message_id=msg["message_id"],
                              text=f"{msg.get('text') or ''}\n{word}"[:CHUNK])
        except PhoneError:
            pass

    # ---------------------------------------------------------------- ntfy: notices only (the user's choice: «Обидва на вибір»)
    # A free push app (ntfy.sh, or the user's own ntfy server). Lanterna makes a long random topic: whoever knows its
    # name can read it, so it is kept like a key and never logged. ntfy can't take replies.
    @staticmethod
    def topic() -> str:
        return _vault["get"](NTFY_VAULT)

    def ntfy_status(self) -> dict:
        top = self.topic()
        server = self.s.ntfy_server or NTFY_SERVER
        return {"on": bool(top), "server": server, "topic": top, "url": f"{server}/{top}" if top else "",
                "text": self.s.ntfy_text, "apps": NTFY_APPS, "error": self.ntfy_error}

    def ntfy_on(self, server: str = "") -> dict:
        server = (str(server or "").strip().rstrip("/") or NTFY_SERVER)
        u = urlsplit(server)
        try:
            u.port                                            # a port that isn't a number raises here
        except ValueError:
            return {"ok": False, "error": "server"}
        if (u.scheme != "https" or not re.fullmatch(r"[A-Za-z0-9.-]+", u.hostname or "") or u.username or u.query
                or u.fragment or not re.fullmatch(r"[A-Za-z0-9._~/-]*", u.path)):
            return {"ok": False, "error": "server"}
        top = self.topic() or "lanterna-" + secrets.token_urlsafe(24).replace("_", "x")
        try:
            _vault["set"](NTFY_VAULT, top)
        except Exception as e:                                # noqa: BLE001
            return {"ok": False, "error": "vault", "message": str(e)[:200]}
        self.s.ntfy_server = "" if server == NTFY_SERVER else server
        self.s.save()
        self.add_log("ntfy", server.split("://", 1)[1])
        return {"ok": True, **self.ntfy_status()}

    def ntfy_off(self) -> dict:
        _vault["drop"](NTFY_VAULT)
        self.s.ntfy_server = ""
        self.s.save()
        self.add_log("ntfy_off", "")
        return self.ntfy_status()

    def ntfy_set_text(self, on: bool) -> dict:
        self.s.ntfy_text = bool(on)
        self.s.save()
        return self.ntfy_status()

    def ntfy_test(self) -> dict:
        ok = self._ntfy("Lanterna 🏮", t("Notices from Lanterna will come here.", self.lang()), force_text=True)
        return {"ok": ok, **self.ntfy_status()}

    def _ntfy(self, title: str, text: str, force_text: bool = False) -> bool:
        top = self.topic()
        if not top:
            return False
        lang = self.lang()
        if not (self.s.ntfy_text or force_text):           # only that something came: the text stays on the PC
            text = t("Lanterna has something for you. Open it on the computer.", lang)
        body = {"topic": top, "title": title[:120], "message": text[:3500]}
        try:
            with httpx.Client(timeout=15, transport=self.ntfy_transport, headers={"User-Agent": "Lanterna"}) as c:
                r = c.post(self.s.ntfy_server or NTFY_SERVER, json=body)
        except httpx.HTTPError:
            self.ntfy_error = "network"
            return False
        self.ntfy_error = "" if r.status_code < 300 else ("limit" if r.status_code == 429 else f"HTTP {r.status_code}")
        return r.status_code < 300

    # ---------------------------------------------------------------- to the phone
    def notice(self, title: str, text: str) -> bool:
        """Reminders, the morning card, Lanterna's own messages: also to the phone when the user wants it
        (the Telegram bot and/or ntfy)."""
        sent = False
        if self.topic():
            sent = self._ntfy(title, text)
        if self.s.phone != "telegram" or not self.s.tg_chat or not self.s.phone_notices:
            return sent
        try:
            self.say(f"{title}\n{text}".strip())
            return True
        except PhoneError:
            return sent
