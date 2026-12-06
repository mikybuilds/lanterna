"""Round 176 (1.1.12b11): Lanterna on the phone through the user's own Telegram bot (phone.py).

The user's choices (06.12): «повний чат із картами + тг бота», protection «Вимикач і журнал на ПК». Telegram is a fake
here: no request leaves the computer, and the bot token lives in a dict (conftest)."""
import json
import time

import httpx
import pytest

from lanterna import coder, phone
from lanterna.discovery import Candidate
from lanterna.providers import ToolCall, ToolCalls
from lanterna.router import Router
from test_round_144 import _api
from test_round_147 import _Fake

TOKEN = "123456789:AAH" + "x" * 32
ME, STRANGER = 5550001, 5550002


class FakeTelegram:
    """Telegram's Bot API: updates waiting for getUpdates, and every call Lanterna made."""

    def __init__(self):
        self.updates, self.calls, self.next_id, self.msg_id = [], [], 1, 100

    def handle(self, r: httpx.Request) -> httpx.Response:
        assert r.url.host == "api.telegram.org" and r.url.path.startswith("/bot")
        method, body = r.url.path.rsplit("/", 1)[1], json.loads(r.content or b"{}")
        if not r.url.path.startswith(f"/bot{TOKEN}/"):
            return httpx.Response(401, json={"ok": False, "description": "Unauthorized"})
        self.calls.append((method, body))
        if method == "getMe":
            return httpx.Response(200, json={"ok": True, "result": {"id": 1, "is_bot": True, "username": "my_lantern_bot"}})
        if method == "getUpdates":
            off = body.get("offset") or 0
            out = [u for u in self.updates if u["update_id"] >= off]
            return httpx.Response(200, json={"ok": True, "result": out})
        if method == "sendMessage":
            self.msg_id += 1
            return httpx.Response(200, json={"ok": True, "result": {"message_id": self.msg_id, "text": body["text"]}})
        return httpx.Response(200, json={"ok": True, "result": True})

    def _push(self, kind, payload):
        self.updates.append({"update_id": self.next_id, kind: payload})
        self.next_id += 1

    def write(self, text, chat=ME, chat_type="private", age=0):
        self._push("message", {"message_id": self.next_id, "date": int(time.time() - age), "text": text,
                               "chat": {"id": chat, "type": chat_type}, "from": {"id": chat, "username": "me_on_phone"}})

    def press(self, data, chat=ME, message_id=101):
        self._push("callback_query", {"id": f"q{self.next_id}", "data": data, "from": {"id": chat},
                                      "message": {"message_id": message_id, "text": "❔ card", "chat": {"id": chat, "type": "private"}}})

    def said(self):
        return [b["text"] for m, b in self.calls if m == "sendMessage"]


@pytest.fixture
def tg(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.settings.lang = "en"
    fake = FakeTelegram()
    api.phone.bot = phone.Bot(api.phone.token, httpx.MockTransport(fake.handle))
    monkeypatch.setattr(api.phone, "start", lambda: None)            # the test turns the loop by hand (tick)
    return api, fake


def _paired(api, fake):
    assert api.phone_connect(TOKEN)["ok"]
    code = api.phone_status()["link"].rsplit("start=", 1)[1]
    fake.write(f"/start {code}")
    api.phone.tick()
    return code


def _model(api, replies):
    fake = _Fake(replies)
    router = Router([Candidate("groq", "fake-model", 50)], client_for=lambda pid: fake)
    router.current = router.candidates[0]
    api._get_router = lambda refresh=False: router


# ---------------------------------------------------------------- connecting and pairing
def test_a_wrong_token_is_refused_before_anything_is_kept(tg):
    api, fake = tg
    assert api.phone_connect("not a token") == {"ok": False, "error": "token"}
    assert api.phone_connect("123456789:" + "B" * 35)["error"] == "token"           # Telegram says Unauthorized
    assert phone.Phone.token() == "" and api.settings.phone == ""


def test_the_token_never_shows_in_an_error():
    def boom(r):
        raise httpx.ConnectError(f"can't reach {r.url}")
    bot = phone.Bot(lambda: TOKEN, httpx.MockTransport(boom))
    with pytest.raises(phone.PhoneError) as e:
        bot.call("getMe")
    assert TOKEN not in str(e.value) and e.value.kind == "network"


def test_only_the_link_shown_on_the_pc_pairs_a_phone(tg):
    api, fake = tg
    st = api.phone_connect(TOKEN)
    assert st["ok"] and st["bot"] == "my_lantern_bot" and not st["paired"] and phone.Phone.token() == TOKEN
    link = st["link"]
    assert link.startswith("https://t.me/my_lantern_bot?start=") and len(link.rsplit("=", 1)[1]) >= 20
    fake.write("/start wrong-code", chat=STRANGER)
    fake.write("hello", chat=STRANGER)
    fake.write(f"/start {link.rsplit('=', 1)[1]}", chat=STRANGER, chat_type="group")     # a group never pairs
    api.phone.tick()
    assert not api.phone_status()["paired"] and fake.said() == []                       # strangers get no answer
    fake.write(f"/start {link.rsplit('=', 1)[1]}")
    api.phone.tick()
    st = api.phone_status()
    assert st["paired"] and st["who"] == "@me_on_phone" and st["link"] == "" and api.settings.tg_chat == ME
    assert "is connected" in fake.said()[-1]
    assert [x["kind"] for x in st["log"]][:2] == ["paired", "bot"]


def test_the_code_typed_by_hand_pairs_too_and_guessing_is_cut_short(tg):
    api, fake = tg
    api.phone_connect(TOKEN)
    st = api.phone_status()
    code = st["code"]
    assert len(code) == 9 and code[4] == "-" and not set(code.replace("-", "")) & set("01OI")
    fake.write("/start", chat=STRANGER)                                    # pressed Start without the link
    api.phone.tick()
    assert "Send the code" in fake.said()[-1]
    for i in range(phone.TRIES):                                           # someone guessing
        fake.write(f"AAAA-AAA{i}", chat=STRANGER)
    api.phone.tick()
    assert not api.phone_status()["paired"]
    fake.write(code.lower().replace("-", " "))                             # the old code: dead after 5 wrong tries
    api.phone.tick()
    assert not api.phone_status()["paired"]
    new = api.phone_status()["code"]
    assert new != code
    fake.write(new.lower())
    api.phone.tick()
    assert api.phone_status()["paired"] and api.settings.tg_chat == ME


def test_a_pairing_link_works_once_and_for_a_while(tg, monkeypatch):
    api, fake = tg
    api.phone_connect(TOKEN)
    code = api.phone_status()["link"].rsplit("=", 1)[1]
    t0 = time.time()
    monkeypatch.setattr(phone.time, "time", lambda: t0 + phone.PAIR_S + 1)
    fake.write(f"/start {code}")
    api.phone.tick()
    assert not api.phone_status()["paired"]
    assert api.phone_status()["link"].rsplit("=", 1)[1] != code                        # a new link, the old one is dead


# ---------------------------------------------------------------- the chat
def test_a_message_from_the_phone_is_answered_there_and_kept_on_the_pc(tg):
    api, fake = tg
    _paired(api, fake)
    _model(api, [["Завтра буде сонячно."]])
    fake.write("Яка погода завтра?")
    api.phone.tick()
    api.phone.wait_idle()
    assert fake.said()[-1] == "Завтра буде сонячно."
    tid = api.settings.tg_thread
    assert api.store.thread(tid)["title"].startswith("📱")
    assert [m["content"] for m in api.messages(tid)][-2:] == ["Яка погода завтра?", "Завтра буде сонячно."]
    assert api.phone_status()["log"][0] == {**api.phone_status()["log"][0], "kind": "message", "text": "Яка погода завтра?"}


def test_strangers_and_old_messages_are_not_acted_on(tg):
    api, fake = tg
    _paired(api, fake)
    _model(api, [["should never be asked"]])
    before = len(fake.said())
    fake.write("delete everything", chat=STRANGER)
    fake.write("an hour ago", age=3600)
    api.phone.tick()
    api.phone.wait_idle()
    said = fake.said()[before:]
    assert len(said) == 1 and "was off when you wrote this" in said[0]
    assert not api.settings.tg_thread                                                      # no chat was even made


def test_a_long_answer_comes_in_pieces(tg):
    api, fake = tg
    _paired(api, fake)
    long = "a" * 9000
    _model(api, [[long]])
    fake.write("long please")
    api.phone.tick()
    api.phone.wait_idle()
    pieces = fake.said()[-3:]
    assert "".join(pieces) == long and all(len(p) <= 4096 for p in pieces)


# ---------------------------------------------------------------- cards as buttons
def test_a_card_comes_as_buttons_and_waits_for_the_phone(tg, monkeypatch, tmp_path):
    api, fake = tg
    _paired(api, fake)
    proj = tmp_path / "site"
    proj.mkdir()
    tid = api.store.new_thread("📱 Telegram")
    api.settings.tg_thread = tid
    api.settings.chat_dirs[str(tid)] = str(proj)
    api.set_chat_code(tid, True)
    ran = []
    monkeypatch.setattr(coder, "run", lambda cmd, cwd, timeout=0, stop=None: (ran.append(cmd), (0, "ok", 0.1))[1])
    _model(api, [[ToolCalls([ToolCall("c1", "code_run", json.dumps({"command": "git push origin main"}))])], ["Відправила."]])
    fake.write("запуш")
    api.phone.tick()
    card = None
    for _ in range(200):
        card = next(((m, b) for m, b in fake.calls if m == "sendMessage" and "reply_markup" in b), None)
        if card:
            break
        time.sleep(0.02)
    assert card, "no card came to the phone"
    buttons = card[1]["reply_markup"]["inline_keyboard"][0]
    assert [b["text"] for b in buttons] == ["✓ Confirm", "✕ Cancel"] and "git push origin main" in card[1]["text"]
    assert ran == []                                                                       # it waits for the phone
    fake.press(buttons[0]["callback_data"], chat=STRANGER)                                 # not the paired phone
    api.phone.tick()
    time.sleep(0.2)
    assert ran == []
    fake.press(buttons[0]["callback_data"])
    api.phone.tick()
    api.phone.wait_idle()
    assert ran == ["git push origin main"] and fake.said()[-1] == "Відправила."
    edits = [b for m, b in fake.calls if m == "editMessageText"]
    assert edits and edits[-1]["text"].endswith("✓ Done")
    assert {"card", "confirmed"} <= {x["kind"] for x in api.phone_status()["log"]}


# ---------------------------------------------------------------- the switch, the notices
def test_the_switch_on_the_pc_stops_hearing_the_phone(tg):
    api, fake = tg
    _paired(api, fake)
    st = api.phone_unpair()
    assert not st["paired"] and st["link"] and api.settings.tg_chat == 0
    _model(api, [["never"]])
    n = len(fake.said())
    fake.write("are you there?")
    api.phone.tick()
    api.phone.wait_idle()
    assert len(fake.said()) == n
    assert api.phone_remove()["on"] is False and phone.Phone.token() == "" and api.settings.phone == ""


def test_notices_go_to_the_phone_when_wanted(tg, monkeypatch):
    from lanterna import app as appmod
    api, fake = tg
    _paired(api, fake)
    shown = []
    monkeypatch.setattr(appmod, "notify", lambda title, text: shown.append(title))
    api._notify("Lanterna ⏰", "Buy bread")
    api._notice_thread.join(5)
    assert shown == ["Lanterna ⏰"] and fake.said()[-1] == "Lanterna ⏰\nBuy bread"
    api.phone_notices(False)
    n = len(fake.said())
    api._notify("Lanterna ⏰", "Buy milk")
    api._notice_thread.join(5)
    assert len(fake.said()) == n and shown == ["Lanterna ⏰", "Lanterna ⏰"]


def test_the_pc_is_told_plainly_about_the_automatic_mode(tg):
    api, _ = tg
    api.settings.pc_mode = "full"
    assert api.phone_status()["full_mode"] is True
    api.settings.pc_mode = api.settings.code_mode = "semi"
    assert api.phone_status()["full_mode"] is False


def test_phone_settings_stay_on_this_computer():
    from lanterna import sync
    assert not [k for k in sync.PREFS if k.startswith(("tg_", "phone"))]


def test_the_window_the_terminal_and_the_papers_have_it():
    from pathlib import Path
    from lanterna import gui, i18n
    root = Path(__file__).parents[1]
    js = (root / "src" / "lanterna" / "ui" / "app.js").read_text(encoding="utf-8")
    assert "function openPhone(" in js and 'data-b="phone"' in js and "api.phone_unpair()" in js and "st.full_mode" in js
    tui = (root / "src" / "lanterna" / "tui.py").read_text(encoding="utf-8")
    assert "class PhoneScreen" in tui and "api.phone_unpair()" in tui and '("15b-phone", tui.PhoneScreen)' in \
        (root / "tools" / "tui_shots.py").read_text(encoding="utf-8")
    assert {"phone_status", "phone_connect", "phone_unpair", "phone_remove", "phone_notices"} <= gui.METHODS
    for key in ("Disconnect the phone", "What came from the phone", "Lanterna was off when you wrote this ({time}). Send it again if it still matters."):
        for lang in ("uk", "it", "de", "es", "fr", "pl"):
            assert i18n.t(key, lang) != key, (key, lang)
    readme = (root / "README.md").read_text(encoding="utf-8")
    assert "## Lanterna on your phone" in readme and "**Disconnect the phone**" in readme
    assert "Someone who gets into your Telegram" in (root / "SECURITY.md").read_text(encoding="utf-8")
