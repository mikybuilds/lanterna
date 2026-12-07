"""Round 181 (1.1.12b16): the phone couldn't find the computer (07.12, the user's iPhone: «пише що неможливо найти
цей комп'ютер»). The tunnel answered from outside, but ntfy.sh didn't answer for a moment, so the address never got
into the code's topic. Now the QR code names the tunnel itself, and an address ntfy didn't take is said again."""
import time

import httpx

from lanterna import phoneapp
from test_round_178 import URL, _on, pa  # noqa: F401  (the fixture)


def _wait(cond, s=3.0):
    end = time.time() + s
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_an_address_ntfy_didnt_take_is_said_again(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    monkeypatch.setattr(phoneapp, "RETRY_S", (0.05, 0.05, 0.05))
    down = {"n": 4}                       # the first four posts find the server away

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
