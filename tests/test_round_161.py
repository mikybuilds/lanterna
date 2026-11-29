"""Round 161: a smart home through Home Assistant. Lanterna talks to Home Assistant's own MCP server (the "Model
Context Protocol Server" integration) with a long-lived token. Plain http is allowed only to the home network and only
for this connector, and every change in the home asks first: "always allow" is only for tools that just look."""
import json
from pathlib import Path

import httpx
import pytest

from lanterna import connectors, gui, i18n, keys, mcp

LOCALE = Path(mcp.__file__).parent / "locale"
UI = Path(mcp.__file__).parent / "ui"


# ---------------------------------------------------------------- which addresses
@pytest.mark.parametrize("url", ["http://192.168.1.20:8123", "http://10.0.0.7:8123/", "http://172.20.1.2",
                                 "http://homeassistant.local:8123", "http://homeassistant:8123", "http://hass.lan",
                                 "http://100.101.102.103:8123", "http://[fd00::12]:8123", "http://127.0.0.1:8123",
                                 "https://abcdef.ui.nabu.casa", "https://home.example.org"])
def test_home_addresses(url):
    assert mcp.home_url_ok(url)


@pytest.mark.parametrize("url", ["http://example.com:8123", "http://8.8.8.8", "http://home.example.org",
                                 "http://user:pw@192.168.1.2:8123", "ftp://192.168.1.2", "192.168.1.2", "",
                                 "http://0.0.0.0:8123", "http://224.0.0.1"])
def test_not_home_addresses(url):
    assert not mcp.home_url_ok(url)


def test_what_the_user_types_becomes_the_address_of_its_mcp_server():
    assert connectors.home_address("homeassistant.local:8123") == (
        "http://homeassistant.local:8123", "http://homeassistant.local:8123/api/mcp")
    assert connectors.home_address(" http://192.168.1.20:8123/api/mcp/ ") == (
        "http://192.168.1.20:8123", "http://192.168.1.20:8123/api/mcp")
    assert connectors.home_address("https://abcdef.ui.nabu.casa/")[1] == "https://abcdef.ui.nabu.casa/api/mcp"
    assert connectors.home_address("http://192.168.1.20:8123/mcp_server/sse")[1] == "http://192.168.1.20:8123/api/mcp"
    for bad in ("", "http://example.com", "http://192.168.1.2:99999", "http://192.168.1.2/?x=1", "my home", "x" * 400):
        with pytest.raises(ValueError):
            connectors.home_address(bad)


# ---------------------------------------------------------------- the check before adding
def client(answers):
    seen = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append((req.method, req.url.path, req.headers.get("authorization")))
        a = answers.get((req.method, req.url.path))
        if isinstance(a, Exception):
            raise a
        return httpx.Response(a or 404, json={"message": "API running."})
    c = httpx.Client(transport=httpx.MockTransport(handler))
    c.seen = seen
    return c


def test_home_assistant_is_checked_before_it_is_added():
    base, url = "http://192.168.1.20:8123", "http://192.168.1.20:8123/api/mcp"
    ok = client({("GET", "/api/"): 200, ("POST", "/api/mcp"): 200})
    assert connectors.home_check(base, url, "tok", ok) == ""
    assert ok.seen[0] == ("GET", "/api/", "Bearer tok") and ok.seen[1][:2] == ("POST", "/api/mcp")
    assert connectors.home_check(base, url, "tok", client({("GET", "/api/"): 401})) == "token"
    assert connectors.home_check(base, url, "tok", client({("GET", "/api/"): 200})) == "mcp_off"
    assert connectors.home_check(base, url, "tok", client({("GET", "/api/"): 502})) == "down"
    gone = client({("GET", "/api/"): httpx.ConnectError("no route")})
    assert connectors.home_check(base, url, "tok", gone) == "down"


# ---------------------------------------------------------------- adding it, and the cards
@pytest.fixture
def vault(monkeypatch):
    box = {}
    monkeypatch.setattr(keys, "set_key", lambda n, v: box.__setitem__(n, v))
    monkeypatch.setattr(keys, "stored_key", lambda n: box.get(n))
    monkeypatch.setattr(keys, "delete_key", lambda n: box.pop(n, None))
    return box


@pytest.fixture
def api(monkeypatch, tmp_path, vault):
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    from lanterna.app import Api
    from lanterna.store import Store
    a = Api(store=Store(tmp_path / "t.db"), scheduler=False)
    monkeypatch.setattr(a.mcp, "start", lambda: None)
    yield a
    a.mcp.stop_all()


def test_the_window_may_add_home_assistant():
    assert "connector_add_home" in gui.METHODS


def test_adding_home_assistant(api, monkeypatch, vault):
    assert api.connector_add_home("homeassistant.local:8123", "tok") == {"ok": False, "error": "off"}
    api.mcp.cfg["enabled"] = True
    mcp.save(api.mcp.cfg)
    assert api.connector_add_home("http://example.com", "tok") == {"ok": False, "error": "address"}
    assert api.connector_add_home("homeassistant.local:8123", "  ") == {"ok": False, "error": "token"}
    asked = []
    monkeypatch.setattr(connectors, "home_check", lambda base, url, tok, client=None: asked.append((url, tok)) or "mcp_off")
    assert api.connector_add_home("homeassistant.local:8123", "Bearer tok") == {"ok": False, "error": "mcp_off"}
    assert asked == [("http://homeassistant.local:8123/api/mcp", "tok")]
    monkeypatch.setattr(connectors, "home_check", lambda base, url, tok, client=None: "")
    r = api.connector_add_home("http://192.168.1.20:8123", "tok")
    assert r["ok"]
    srv = next(s for s in r["mcp"]["servers"] if s["catalog"] == "home-assistant")
    assert srv["home"] and srv["where"] == "http://192.168.1.20:8123/api/mcp" and srv["kind"] == "http"
    assert json.loads(vault[f"mcp-{srv['id']}"])["headers"] == {"Authorization": "Bearer tok"}
    assert next(c for c in r["catalog"] if c["id"] == "home-assistant")["added"] == srv["id"]


def test_plain_http_away_from_home_stays_closed(api):
    api.mcp.cfg["enabled"] = True
    with pytest.raises(mcp.McpError):
        api.mcp.add("Mine", "http", "http://192.168.1.20:8123/api/mcp")       # not the home connector
    with pytest.raises(mcp.McpError):
        api.mcp.add("Home", "http", "http://example.com/api/mcp", home=True)
    with pytest.raises(mcp.McpError):
        mcp._Http("http://192.168.1.20:8123/api/mcp", {})
    h = mcp._Http("http://192.168.1.20:8123/api/mcp", {}, home=True)
    assert h.url.endswith("/api/mcp")
    h.client.close()


def test_only_looking_may_run_without_asking(api, monkeypatch):
    api.mcp.cfg["enabled"] = True
    sid = api.mcp.add("Home Assistant", "http", "http://192.168.1.20:8123/api/mcp", headers={"Authorization": "Bearer t"},
                      catalog="home-assistant", home=True)
    api.mcp.update(sid, allow=["GetLiveContext", "HassTurnOn", "HassLightSet", "HassListAddItem", "HassTimerStatus"])
    conf = next(c for c in api.mcp.cfg["servers"] if c["id"] == sid)
    assert conf["allow"] == ["GetLiveContext", "HassTimerStatus"] and conf["home"]
    for name in ("GetLiveContext", "GetDateTime", "HassGetState", "HassClimateGetTemperature", "HassTimerStatus",
                 "HassShoppingListLastItems", "todo_get_items"):
        assert mcp.reads_only(name), name
    for name in ("HassTurnOn", "HassTurnOff", "HassLightSet", "HassClimateSetTemperature", "HassSetPosition",
                 "HassListAddItem", "HassListCompleteItem", "list_remove", "read_write", "get_or_create",
                 "get_ready_for_bed", "script_open_garage", "get_state", "Getaway", "getter", ""):
        assert not mcp.reads_only(name), name
    called = []

    class Srv:
        name, state, tools, error = "Home Assistant", "ready", [], ""

        def call(self, tool, args):
            called.append(tool)
            return "done"

        def stop(self):
            pass
    api.mcp.servers[sid] = Srv()
    conf["allow"] = ["GetLiveContext", "HassTurnOn"]           # even when written into the file by hand
    out = api.mcp.run(sid, "HassTurnOn", {"name": "Front door"})
    assert "needs the user's OK" in out and called == []        # no one here to confirm: nothing happens
    assert "done" in api.mcp.run(sid, "GetLiveContext", {}) and called == ["GetLiveContext"]
    seen = {}

    def propose(kind, data, go):                               # stop at the card: what would it say?
        seen.update(data)
        raise RuntimeError
    monkeypatch.setattr(api.mcp.actions._local, "sink", object(), raising=False)
    monkeypatch.setattr(api.mcp.actions, "propose", propose)
    conf["allow"] = []
    for tool, home in (("HassTurnOn", True), ("HassTimerStatus", False)):     # the card says so only for a change
        seen.clear()
        with pytest.raises(RuntimeError):
            api.mcp.run(sid, tool, {})
        assert seen["home"] is home, tool
    st = next(s for s in api.mcp.status()["servers"] if s["id"] == sid)
    assert st["home"]


def test_the_card_says_it_changes_the_home(api):
    from lanterna.app import card_text
    text = card_text("mcp_call", {"name": "Home Assistant: HassTurnOn", "server": "Home Assistant", "tool": "HassTurnOn",
                                  "kind": "http", "home": True, "preview": "{}"}, "en")
    assert "in your home" in text
    assert "in your home" not in card_text("mcp_call", {"server": "Notion", "kind": "http"}, "en")


# ---------------------------------------------------------------- the catalog and the window
def test_the_catalog_has_home_assistant_and_says_why_not_google_home():
    ha, gh = connectors.BY_ID["home-assistant"], connectors.BY_ID["google-home"]
    assert ha["auth"] == "home" and ha["cat"] == "home" and ha["url"] == ""
    assert gh["auth"] == "closed" and gh["instead"] == "home-assistant" and "Home Assistant" in gh["why"]
    assert connectors.CATEGORIES["home"] == "Smart home"


def test_the_window_asks_for_the_address_and_the_token():
    js = (UI / "app.js").read_text(encoding="utf-8")
    assert "function homeDialog(" in js and "api.connector_add_home(" in js and 'c.auth === "home"' in js
    assert "s.home && !x.reads" in js and "d.home" in js and '"home-assistant"' in js
    home = js[js.index("function homeDialog("):js.index("function whyClosed(")]
    assert 'class="keysteps"' in home and "d.close()" in home and 'e.key === "Enter"' in home
    assert 'role="button" tabindex="0"' in js and "Use {name} instead." in js
    logos = (UI / "logos.js").read_text(encoding="utf-8")
    assert '"home-assistant":["18BCF2"' in logos and '"google-home":["4285F4"' in logos


def test_only_the_top_dialog_answers_and_the_focus_comes_back():
    js = (UI / "app.js").read_text(encoding="utf-8")
    d = js[js.index("function dialog("):js.index("function", js.index("function dialog(") + 10)]
    assert 'aria-modal="true"' in d and "v.remove = () =>" in d and "back.focus()" in d
    assert "spot = spotOf(before)" in d and "spotAgain(spot)" in d     # drawn again meanwhile: its copy
    assert "nth: [...root.querySelectorAll(key)].indexOf(el)" in js       # the same copy of a + that is there twice
    assert '.veil:not(.closing)")].pop()' in d and 'e.key !== "Tab"' in d


def test_the_connectors_page_keeps_the_keyboard_where_it_was():
    js = (UI / "app.js").read_text(encoding="utf-8")
    page = js[js.index("function openConnectors("):js.index("function", js.index("async function refresh()") + 30)]
    assert "if (raw !== was) paint(); else later();" in page            # nothing new: nothing drawn again
    assert "const g = spotAgain(at, body) || head.querySelector(" in page    # or the tab, when it is gone there
    assert "try { await load(); } catch (e) { return later(); }" in page
    home = js[js.index("function homeDialog("):js.index("function whyClosed(")]
    assert 'setAttribute("aria-invalid", "true")' in home and "f.oninput = () => fresh(f);" in home
    css = (UI / "style.css").read_text(encoding="utf-8")
    assert ".cn-card.closed .cn-about { -webkit-line-clamp: 3; }" in css
    assert '.field[aria-invalid="true"] { border-color: var(--red); }' in css
    assert '.field[aria-invalid="true"]:focus { outline: 1px solid var(--red); outline-offset: 0; }' in css


HOME_STRINGS = ["Smart home", "Connect Home Assistant", "It changes something in your home: Lanterna asks every time.",
                "Home Assistant didn't accept the token. Make a new long-lived access token and paste all of it.",
                "Tools that change something in your home always ask first. Only the ones that just look can run without asking.",
                "This changes something in your home.", "Use {name} instead.",
                "Paste the long-lived access token you made in Home Assistant (step 3)."]


def test_the_new_words_are_translated():
    for s in HOME_STRINGS:
        assert i18n._T[s]["uk"] and i18n._T[s]["it"], s
        for lang in ("de", "es", "fr", "pl"):
            assert json.loads((LOCALE / f"{lang}.json").read_text(encoding="utf-8"))[s], (lang, s)
