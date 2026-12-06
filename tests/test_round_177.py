"""Round 177 (1.1.12b12): notices on the phone through ntfy (phone.py), the second channel next to Telegram.

The user's choice (06.12): «Обидва на вибір». ntfy is a fake here: no request leaves the computer, and the secret
topic lives in a dict (conftest)."""
import json
import re

import httpx
import pytest

from lanterna import gui, i18n, phone
from test_round_144 import _api
from test_round_176 import FakeTelegram, TOKEN, _paired

NEW = ["Notices on the phone (ntfy)", "On · {server}", "Install ntfy on the phone:", "Your own ntfy server", "Server",
       "Press Turn on here: Lanterna makes a secret topic only you know.",
       "In ntfy, press + and subscribe to that topic.",
       "In ntfy on the phone, press +, paste this topic and press Subscribe. Server: {server}.",
       "Keep the topic like a password: whoever knows it can read the notices.", "Show the text in the notice",
       "Off: the notice only says that something came; the text stays on the computer.", "Turn off notices",
       "Send a test", "Sent. It should be on the phone in a moment.",
       "Turn off notices through ntfy? The topic is removed from this computer.",
       "Notices from Lanterna will come here.", "Lanterna has something for you. Open it on the computer.",
       "The server address must start with https:// and have no spaces.",
       "The ntfy server can't be reached now. Check the internet and try again.",
       "The ntfy server says too many notices for now. Later ones will go through.",
       "ntfy notices on", "ntfy notices off"]


class FakeNtfy:
    """An ntfy server: every notice it got, and the answer it gives."""

    def __init__(self, status=200):
        self.got, self.status = [], status

    def handle(self, r: httpx.Request) -> httpx.Response:
        self.got.append((str(r.url), r.method, json.loads(r.content)))
        return httpx.Response(self.status, json={"id": "x"})


@pytest.fixture
def nt(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.settings.lang = "en"
    fake = FakeNtfy()
    api.phone.ntfy_transport = httpx.MockTransport(fake.handle)
    monkeypatch.setattr(api.phone, "start", lambda: None)
    return api, fake


def test_turning_on_makes_a_long_secret_topic_kept_in_the_secure_store(nt):
    api, _ = nt
    assert api.ntfy_status()["on"] is False
    st = api.ntfy_on("")
    assert st["ok"] and st["on"] and st["server"] == "https://ntfy.sh"
    top = st["topic"]
    assert re.fullmatch(r"lanterna-[A-Za-z0-9-]{30,}", top) and phone.Phone.topic() == top
    assert top not in json.dumps(api.settings.__dict__, default=str)             # not in the settings file
    assert api.ntfy_on("")["topic"] == top                                         # turning on again keeps it
    phone._vault["drop"](phone.NTFY_VAULT)
    assert api.ntfy_on("")["topic"] != top                                         # a new one each time from zero


@pytest.mark.parametrize("bad", ["http://ntfy.sh", "ntfy.sh", "https://ntfy.sh/a b", "https://u" + "@ntfy.sh",
                                 "https://ntfy.sh?x=1", "https://ntfy.sh:port", "javascript:alert(1)", "https://"])
def test_only_a_plain_https_server_is_taken(nt, bad):
    api, _ = nt
    assert api.ntfy_on(bad) == {"ok": False, "error": "server"}
    assert phone.Phone.topic() == ""


def test_an_own_server_is_used_and_remembered(nt):
    api, fake = nt
    st = api.ntfy_on("https://ntfy.example.org/")
    assert st["server"] == "https://ntfy.example.org" and api.settings.ntfy_server == "https://ntfy.example.org"
    assert api.ntfy_test()["ok"]
    assert fake.got[-1][0] == "https://ntfy.example.org"


def test_a_notice_is_json_with_the_topic_title_and_text(nt):
    api, fake = nt
    top = api.ntfy_on("")["topic"]
    assert api.phone.notice("Lanterna ⏰", "Buy bread")
    url, method, body = fake.got[-1]
    assert (url, method) == ("https://ntfy.sh", "POST")
    assert body == {"topic": top, "title": "Lanterna ⏰", "message": "Buy bread"}


def test_with_the_text_off_only_that_something_came_leaves_the_pc(nt):
    api, fake = nt
    api.ntfy_on("")
    assert api.ntfy_text(False)["text"] is False
    api.phone.notice("Lanterna ⏰", "Doctor at 15:00, room 12")
    msg = fake.got[-1][2]["message"]
    assert "Doctor" not in msg and msg == "Lanterna has something for you. Open it on the computer."
    api.ntfy_test()                                                                # the test always shows its text
    assert fake.got[-1][2]["message"] == "Notices from Lanterna will come here."


def test_server_troubles_are_said_plainly(nt):
    api, fake = nt
    api.ntfy_on("")
    fake.status = 429
    r = api.ntfy_test()
    assert r["ok"] is False and r["error"] == "limit"
    fake.status = 200
    assert api.ntfy_test()["error"] == ""

    def down(r):
        raise httpx.ConnectError("no internet")
    api.phone.ntfy_transport = httpx.MockTransport(down)
    assert api.ntfy_test()["error"] == "network"


def test_turning_off_removes_the_topic_and_nothing_more_is_sent(nt):
    api, fake = nt
    api.ntfy_on("https://ntfy.example.org")
    st = api.ntfy_off()
    assert st["on"] is False and phone.Phone.topic() == "" and api.settings.ntfy_server == ""
    n = len(fake.got)
    assert api.phone.notice("Lanterna ⏰", "Buy bread") is False and len(fake.got) == n
    kinds = [x["kind"] for x in api.phone.log()]
    assert kinds[-2:] == ["ntfy", "ntfy_off"]


def test_a_notice_goes_to_both_channels_when_both_are_on(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.settings.lang = "en"
    tg, nt = FakeTelegram(), FakeNtfy()
    api.phone.bot = phone.Bot(api.phone.token, httpx.MockTransport(tg.handle))
    api.phone.ntfy_transport = httpx.MockTransport(nt.handle)
    monkeypatch.setattr(api.phone, "start", lambda: None)            # the test turns the loop by hand
    _paired(api, tg)
    api.ntfy_on("")
    from lanterna import app as appmod
    monkeypatch.setattr(appmod, "notify", lambda title, text: None)
    api._notify("Lanterna ⏰", "Buy bread")
    api._notice_thread.join(5)
    assert tg.said()[-1] == "Lanterna ⏰\nBuy bread" and nt.got[-1][2]["message"] == "Buy bread"
    assert TOKEN not in json.dumps(nt.got)


def test_the_window_and_the_terminal_reach_ntfy():
    assert {"ntfy_status", "ntfy_on", "ntfy_off", "ntfy_test", "ntfy_text"} <= gui.METHODS
    from pathlib import Path
    js = (Path(gui.__file__).parent / "ui" / "app.js").read_text(encoding="utf-8")
    assert "function openNtfy" in js and 'data-b="ntfy"' in js
    from lanterna import tui
    assert tui.NtfyScreen and set(tui.NTFY_ERRS) == {"server", "vault", "network", "limit"}


def test_new_strings_are_translated_everywhere():
    for s in NEW:
        assert {"uk", "it"} <= set(i18n._T[s]), s
        for lang in i18n.FILE_LANGS:
            assert i18n.catalog(lang).get(s), (lang, s)
