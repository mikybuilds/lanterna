"""Round 178 (1.1.12b13): the Lanterna app on the phone (phoneapp.py, phone_app/), through a Cloudflare quick tunnel.

The user's choices (06.12): an app from a site, on the home screen of an iPhone or an Android; the connection
«Cloudflare Tunnel»; protection «Вимикач і журнал на ПК». cloudflared and ntfy are fakes here: the small server runs
on 127.0.0.1 and the test talks to it there; nothing leaves the computer."""
import json
import threading
import time

import httpx
import pytest

from lanterna import gui, i18n, phone, phoneapp
from lanterna.discovery import Candidate
from lanterna.router import Router
from test_round_144 import _api
from test_round_147 import _Fake

URL = "https://brave-lantern-words-here.trycloudflare.com"


class FakeCloudflared:
    """cloudflared: says its address like the real one (in a box in its log), then runs until it is stopped."""

    def __init__(self, url=URL, fail=False):
        self.url, self.fail, self.args, self.stopped = url, fail, None, threading.Event()

    def __call__(self, args, **kw):
        self.args = args
        self.stopped = threading.Event()            # each start is a new process
        fake = self

        class Proc:
            def __init__(self):
                self.ev = fake.stopped
                lines = ["2026-12-07T00:00:00Z INF Requesting new quick Tunnel on trycloudflare.com...\n"]
                if fake.fail:
                    lines.append("2026-12-07T00:00:01Z ERR failed to request quick Tunnel: Post \"https://api.trycloudflare.com/tunnel\": dial tcp: no such host\n")
                else:
                    lines += ["2026-12-07T00:00:01Z INF |  Your quick Tunnel has been created! Visit it at:  |\n",
                              f"2026-12-07T00:00:01Z INF |  {fake.url}  |\n"]
                self.stdout = iter(lines)

            def poll(self):
                return 0 if self.ev.is_set() or fake.fail else None

            def wait(self, timeout=None):
                if not fake.fail:
                    self.ev.wait(timeout or 10)
                return 0

            def terminate(self):
                self.ev.set()

            kill = terminate
        return Proc()


class FakeNtfy:
    def __init__(self):
        self.got = []

    def handle(self, r):
        self.got.append(json.loads(r.content))
        return httpx.Response(200, json={"id": "x"})

    def said(self, topic):
        return [m["message"] for m in self.got if m["topic"] == topic]


@pytest.fixture
def pa(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.settings.lang = "en"
    app = api.phone_app
    cf, nt = FakeCloudflared(), FakeNtfy()
    app.popen, app.which, app.env = cf, (lambda name: "C:/Program Files (x86)/cloudflared/cloudflared.exe"), {}
    app.ntfy_transport = httpx.MockTransport(nt.handle)
    app.reach = lambda url: True                      # the made-up tunnel "answers from the internet" at once
    monkeypatch.setattr(phoneapp, "REACH_S", (0, 5))
    yield api, cf, nt
    app.turn_off()


def _on(api):
    st = api.phone_app_on()
    assert st["ok"], st
    for _ in range(100):
        if api.phone_app_status()["url"]:
            break
        time.sleep(0.02)
    return api.phone_app_status()


def _base(api):
    return f"http://127.0.0.1:{api.phone_app.srv.server_address[1]}"


def _pair(api):
    code = api.phone_app_status()["code"]
    r = httpx.post(_base(api) + "/api/pair", json={"code": code.lower(), "name": "iPhone"})
    assert r.status_code == 200, r.text
    return r.json()


def _call(api, token, name, **args):
    return httpx.post(f"{_base(api)}/api/{name}", json=args, headers={"Authorization": "Bearer " + token}, timeout=20)


def _model(api, replies):
    fake = _Fake(replies)
    router = Router([Candidate("groq", "fake-model", 50)], client_for=lambda pid: fake)
    router.current = router.candidates[0]
    api._get_router = lambda refresh=False: router


# ---------------------------------------------------------------- turning on
def test_without_cloudflared_it_says_so_and_starts_nothing(pa):
    api, cf, _ = pa
    api.phone_app.which = lambda name: None
    r = api.phone_app_on()
    assert r["ok"] is False and r["error"] == "cloudflared" and r["cloudflared"] is False
    assert api.phone_app.srv is None and cf.args is None and api.settings.phone_app is False


def test_turning_on_starts_a_tunnel_to_this_computer_only(pa):
    api, cf, nt = pa
    st = _on(api)
    port = api.phone_app.srv.server_address
    assert port[0] == "127.0.0.1"                                       # nothing listens to the network
    assert cf.args[1:] == ["tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port[1]}"]
    assert st["on"] and st["tunnel"] == "on" and st["url"] == URL and api.settings.phone_app is True
    code = st["code"].replace("-", "")
    assert len(code) == 10 and all(c in phone._ALPHABET for c in code)
    topic = api.phone_app.topic()
    assert topic.startswith("lanterna-app-") and len(topic) > 40 and topic not in json.dumps(st)
    assert nt.said(topic) == [URL]                                       # where the paired phones find it
    assert nt.said(phoneapp.pair_topic(code)) == [URL]                   # where a phone with the code finds it


def test_a_tunnel_that_fails_says_cloudflareds_own_words(pa):
    api, cf, _ = pa
    cf.fail = True
    api.phone_app_on()
    for _ in range(100):
        if api.phone_app_status()["tunnel"] == "error":
            break
        time.sleep(0.02)
    st = api.phone_app_status()
    assert st["tunnel"] == "error" and "failed to request quick Tunnel" in st["error"]


# ---------------------------------------------------------------- pairing
def test_only_the_code_on_the_screen_pairs_a_phone_and_only_once(pa):
    api, _, _ = pa
    _on(api)
    r = httpx.post(_base(api) + "/api/pair", json={"code": "AAAAA-BBBBB", "name": "x"})
    assert r.status_code == 403 and r.json()["error"] == "code"
    j = _pair(api)
    assert j["ok"] and len(j["token"]) >= 40 and j["topic"] == api.phone_app.topic() and j["ntfy"] == "https://ntfy.sh"
    saved = (api.phone_app._path()).read_text(encoding="utf-8")
    assert j["token"] not in saved and phoneapp._hash(j["token"]) in saved          # only its hash is kept
    assert api.phone_app_status()["code"] == ""                                     # one code, one phone
    assert api.phone_app_status()["devices"][0]["name"] == "iPhone"
    assert "app_paired" in [x["kind"] for x in api.phone.log()]


def test_guessing_the_code_is_cut_short(pa, monkeypatch):
    api, _, _ = pa
    monkeypatch.setattr(phoneapp.time, "sleep", lambda s: None)
    _on(api)
    for _ in range(phoneapp.TRIES):
        r = httpx.post(_base(api) + "/api/pair", json={"code": "AAAAABBBBB"})
    assert r.json()["error"] == "tries" and api.phone_app_status()["code"] == ""
    assert api.phone_app.pair(api.phone_app.code or "AAAAABBBBB", "x")["ok"] is False


def test_a_code_typed_any_way_counts_and_expires():
    assert phoneapp.clean_code("abcde-fghjk") == "ABCDEFGHJK"
    assert phoneapp.clean_code(" abcde fghjk ") == "ABCDEFGHJK" and phoneapp.clean_code("AB0DEFGH1K") == ""
    assert phoneapp.clean_code("ABCDE") == "" and phoneapp.clean_code("ABCDEFGHJ!") == ""
    assert phoneapp.pair_topic("ABCDEFGHJK").startswith("lanterna-pair-") and len(phoneapp.pair_topic("ABCDEFGHJK")) == 54


def test_the_pair_topic_is_the_same_one_the_phone_computes():
    # the same steps as pairTopic() in phone_app/app.js: SHA-256 of "lanterna-pair:" + the code, first 40 hex
    import hashlib
    want = "lanterna-pair-" + hashlib.sha256(b"lanterna-pair:ABCDEFGHJK").hexdigest()[:40]
    assert phoneapp.pair_topic("ABCDEFGHJK") == want
    js = (phoneapp.APP_DIR / "app.js").read_text(encoding="utf-8")
    assert '"lanterna-pair:" + code' in js and '"lanterna-pair-"' in js and ".slice(0, 40)" in js
    assert f'const ALPHA = "{phone._ALPHABET}"' in js


# ---------------------------------------------------------------- what the phone may do
def test_without_a_token_nothing_but_the_app_itself_answers(pa, monkeypatch):
    api, _, _ = pa
    monkeypatch.setattr(phoneapp.time, "sleep", lambda s: None)
    _on(api)
    b = _base(api)
    assert httpx.get(b + "/api/ping").json() == {"lanterna": 1}
    assert "<title>Lanterna</title>" in httpx.get(b + "/").text
    assert httpx.get(b + "/../phoneapp.py").status_code == 404
    assert httpx.get(b + "/%2e%2e/phoneapp.py").status_code == 404
    assert httpx.post(b + "/api/threads", json={}).status_code == 401
    assert _call(api, "x" * 43, "threads").status_code == 401
    token = _pair(api)["token"]
    assert _call(api, token, "save_settings", lang="uk").status_code == 404      # only the chat is reachable
    assert _call(api, token, "threads").status_code == 200
    r = httpx.options(b + "/api/threads")
    assert r.headers["access-control-allow-origin"] == "*" and "Authorization" in r.headers["access-control-allow-headers"]


def test_a_whole_chat_from_the_phone(pa):
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    _model(api, [["Tomorrow you have ", "nothing planned."]])
    r = _call(api, token, "send", tid=0, text="What do I have tomorrow?").json()
    assert r["tid"] > 0 and r["stream"]
    text, p = "", {}
    for _ in range(200):
        p = _call(api, token, "poll", sid=r["stream"], offset=len(text)).json()
        text = p.get("final") or text + (p.get("text") or "")
        if p.get("done"):
            break
        time.sleep(0.02)
    assert p["done"] and "nothing planned" in text
    msgs = _call(api, token, "messages", tid=r["tid"]).json()["messages"]
    assert {k: msgs[0][k] for k in ("role", "text")} == {"role": "user", "text": "What do I have tomorrow?"}
    assert msgs[0]["at"] > 0 and msgs[-1]["role"] == "assistant"
    ids = [x["id"] for x in _call(api, token, "threads").json()["threads"]]
    assert r["tid"] in ids
    assert _call(api, token, "messages", tid=999999).json() == {"error": "chat"}
    assert _call(api, token, "confirm", id="nope").json()["state"] == "expired"
    assert "message" in [x["kind"] for x in api.phone.log()]


def test_removing_a_phone_on_the_computer_shuts_it_out_at_once(pa):
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    did = api.phone_app_status()["devices"][0]["id"]
    assert api.phone_app_forget(did)["devices"] == []
    assert _call(api, token, "threads").status_code == 401
    assert "app_removed" in [x["kind"] for x in api.phone.log()]


def test_turning_off_stops_the_tunnel_and_the_server(pa):
    api, cf, _ = pa
    _on(api)
    b = _base(api)
    st = api.phone_app_off()
    assert st["on"] is False and st["tunnel"] == "off" and cf.stopped.is_set() and api.settings.phone_app is False
    with pytest.raises(httpx.HTTPError):
        httpx.get(b + "/api/ping", timeout=2)
    assert [x["kind"] for x in api.phone.log()][-2:] == ["app_on", "app_off"]


def test_it_comes_back_by_itself_only_with_a_paired_phone(pa):
    api, cf, _ = pa
    api.settings.phone_app = True
    api.phone_app.start()
    time.sleep(0.1)
    assert api.phone_app.srv is None                                      # nobody paired: nothing starts
    _on(api)
    _pair(api)
    api.phone_app_off()
    api.settings.phone_app = True
    api.phone_app.start()
    for _ in range(100):
        if api.phone_app.srv and api.phone_app_status()["url"]:
            break
        time.sleep(0.02)
    assert api.phone_app_status()["url"] == URL and api.phone_app_status()["code"] == ""


# ---------------------------------------------------------------- the app's own files
def test_the_app_can_go_on_a_home_screen():
    d = phoneapp.APP_DIR
    man = json.loads((d / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert man["display"] == "standalone" and {i["sizes"] for i in man["icons"]} >= {"192x192", "512x512"}
    html = (d / "index.html").read_text(encoding="utf-8")
    for need in ('rel="manifest"', 'rel="apple-touch-icon"', "apple-mobile-web-app-capable", "Content-Security-Policy"):
        assert need in html, need
    for f in ("app.js", "style.css", "sw.js", "icon.svg", "icon-192.png", "icon-512.png", "apple-touch-icon.png"):
        assert (d / f).is_file(), f
    sw = (d / "sw.js").read_text(encoding="utf-8")
    assert '"/api/"' in sw                                                 # talking to the computer is never cached


def test_the_app_speaks_every_language_of_lanterna(pa):
    api, _, _ = pa
    _on(api)
    got = httpx.get(_base(api) + "/strings.json").json()
    assert set(got) == set(i18n.LANGS)
    for s in phoneapp.STRINGS:
        assert {"uk", "it"} <= set(i18n._T.get(s, {})) or s == "Lanterna", s
        for lang in i18n.FILE_LANGS:
            assert i18n.catalog(lang).get(s) or s == "Lanterna", (lang, s)
    js = (phoneapp.APP_DIR / "app.js").read_text(encoding="utf-8")
    import re
    used = set(re.findall(r'\bt\("((?:[^"\\]|\\.)*)"', js)) | set(
        re.findall(r'(?:expired|tries|too_long|exists|not_text|too_many|too_big): "([^"]+)"', js))
    assert used <= set(phoneapp.STRINGS), used - set(phoneapp.STRINGS)


def test_the_window_and_the_terminal_reach_the_phone_app():
    assert {"phone_app_status", "phone_app_on", "phone_app_off", "phone_app_code", "phone_app_forget",
            "phone_app_install"} <= gui.METHODS


def test_settings_saved_from_many_threads_at_once_never_fail(tmp_path, monkeypatch):
    # the phone's threads, the scheduler and the window can save together (seen on CI: settings.tmp was gone)
    api = _api(tmp_path, monkeypatch)
    errors = []

    def save():
        try:
            for _ in range(30):
                api.settings.save()
        except OSError as e:
            errors.append(e)
    ts = [threading.Thread(target=save) for _ in range(6)]
    for t_ in ts:
        t_.start()
    for t_ in ts:
        t_.join()
    assert errors == []
