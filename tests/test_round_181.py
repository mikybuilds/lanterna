"""Round 181 (1.1.12b16): the phone couldn't find the computer (07.12, the user's iPhone: «пише що неможливо найти
цей комп'ютер»). The tunnel answered from outside, but ntfy.sh didn't answer for a moment, so the address never got
into the code's topic. Now the QR code names the tunnel itself, and an address ntfy didn't take is said again."""
import time

import httpx
import pytest

from lanterna import phoneapp
from test_round_178 import URL, _on, pa  # noqa: F401  (the fixture)


def _wait(cond, s=10.0):
    end = time.time() + s
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_an_address_ntfy_didnt_take_is_said_again(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    monkeypatch.setattr(phoneapp, "RETRY_S", (0.05,) * 5)   # enough tries even if all four misses hit one topic
    down = {"n": 4}                       # the first four posts find the server away (b40 Windows CI: they did)

    def handle(r):
        if down["n"] > 0:
            down["n"] -= 1
            raise httpx.ConnectTimeout("away", request=r)
        return nt.handle(r)
    api.phone_app.ntfy_transport = httpx.MockTransport(handle)
    st = _on(api)
    code = st["code"].replace("-", "")
    assert _wait(lambda: nt.said(api.phone_app.topic()) == [URL])
    assert _wait(lambda: nt.said(phoneapp.pair_topic(code)) == [URL])


def test_it_stops_trying_when_the_code_is_gone(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    monkeypatch.setattr(phoneapp, "RETRY_S", (0.2, 0.2))
    tried = []

    def handle(r):
        tried.append(r)
        raise httpx.ConnectTimeout("away", request=r)
    api.phone_app.ntfy_transport = httpx.MockTransport(handle)
    _on(api)
    api.phone_app.code = ""               # paired, or a new code: the old one isn't said any more
    api.phone_app.turn_off()              # and with the app off nothing is said at all
    n = len(tried)
    time.sleep(0.6)
    assert len(tried) == n


def test_the_qr_link_names_the_tunnel_so_ntfy_isnt_needed(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    st = _on(api)
    assert api.phone_app.link(st["code"].replace("-", "")).endswith("&t=brave-lantern-words-here")
    monkeypatch.setattr(phoneapp, "SITE", "")
    assert api.phone_app.link(st["code"].replace("-", "")) == f"{URL}#{st['code']}"   # the tunnel's own page


def test_the_qr_code_waits_until_the_tunnel_answers_from_outside(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    monkeypatch.setattr(phoneapp, "REACH_S", (0, 30))
    answers = {"ok": False}
    asked = []
    api.phone_app.reach = lambda url: asked.append(url) or answers["ok"]
    api.phone_app_on()
    assert _wait(lambda: asked)                               # cloudflared said its address: Lanterna asks it
    st = api.phone_app_status()
    assert st["tunnel"] == "starting" and st["url"] == "" and st["qr"] == []
    assert nt.said(api.phone_app.topic()) == []               # and tells no phone yet
    answers["ok"] = True
    assert _wait(lambda: api.phone_app_status()["tunnel"] == "on", 8)
    st = api.phone_app_status()
    assert st["url"] == URL and st["qr"] and asked[0] == URL
    assert _wait(lambda: nt.said(api.phone_app.topic()) == [URL])


def test_the_check_asks_cloudflares_dns_and_never_this_computers(monkeypatch):
    host = "brave-lantern-words-here.trycloudflare.com"
    seen, pinged = [], []

    def handle(r):
        seen.append(r.url)
        return httpx.Response(200, json={"Status": 0, "Answer": [{"name": host, "type": 5, "data": "x."},
                                                                   {"name": host, "type": 1, "data": "104.16.230.132"}]})
    monkeypatch.setattr(phoneapp.socket, "getaddrinfo", lambda *a, **k: pytest.fail("asked this computer's DNS"))
    app = phoneapp.PhoneApp.__new__(phoneapp.PhoneApp)
    app.reach_transport = httpx.MockTransport(handle)
    monkeypatch.setattr(phoneapp.PhoneApp, "_ping_at", staticmethod(lambda ip, h: pinged.append((ip, h)) or True))
    assert app.reach(URL)
    assert seen[0].host == "cloudflare-dns.com" and seen[0].params["name"] == host
    assert pinged == [("104.16.230.132", host)]                  # by that address, TLS for the tunnel's name
    # not known yet: no address, no ping
    app.reach_transport = httpx.MockTransport(lambda r: httpx.Response(200, json={"Status": 3}))
    pinged.clear()
    assert not app.reach(URL) and pinged == []


def test_the_ping_by_address_wants_lanternas_answer(monkeypatch):
    class Sock:
        def __init__(self, reply):
            self.reply, self.sent = [reply, b""], b""

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def sendall(self, b):
            self.sent += b

        def recv(self, n):
            return self.reply.pop(0)
    for reply, ok in ((b'HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n{"lanterna": 1}', True),
                      (b"HTTP/1.1 530 \r\n\r\nerror code: 1033", False)):       # Cloudflare's own page: not yet
        s = Sock(reply)
        monkeypatch.setattr(phoneapp.socket, "create_connection", lambda addr, timeout: s)
        monkeypatch.setattr(phoneapp.ssl, "create_default_context",
                            lambda: type("C", (), {"wrap_socket": lambda self, raw, server_hostname: raw})())
        assert phoneapp.PhoneApp._ping_at("104.16.230.132", "x.trycloudflare.com") is ok
        assert s.sent.startswith(b"GET /api/ping HTTP/1.1\r\nHost: x.trycloudflare.com\r\n")


def test_a_cloudflared_left_by_an_older_lanterna_is_stopped(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    from lanterna.config import data_dir
    (data_dir() / phoneapp.PID_FILE).write_text("4242", "utf-8")
    ended = []
    monkeypatch.setattr(phoneapp, "_is_cloudflared", lambda pid: pid in (4242, 5151))
    monkeypatch.setattr(phoneapp, "_end", ended.append)
    _on(api)
    assert ended == [4242] and not (data_dir() / phoneapp.PID_FILE).exists()   # (the fake has no pid to keep)
    (data_dir() / phoneapp.PID_FILE).write_text("777", "utf-8")              # not a cloudflared (any more)
    api.phone_app.turn_off()
    assert not (data_dir() / phoneapp.PID_FILE).exists()
    (data_dir() / phoneapp.PID_FILE).write_text("777", "utf-8")
    _on(api)
    assert ended == [4242]                                    # some other program with that number is left alone
