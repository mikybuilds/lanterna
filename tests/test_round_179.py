"""Round 179 (1.1.12b14): the phone app's own files on a fixed page, so the address to open on the phone stays the same.

The user's choice (07.12): «давай опублікуємо але поки як приватну версію для тестів»: a test page (app-test/), not
found by search engines and not linked anywhere. Only the app's files are there; it finds the computer by the code."""
import importlib.util
import json
import re
from pathlib import Path

from lanterna import i18n, phoneapp
from test_round_178 import URL, _on, pa  # noqa: F401  (the fixture)

ROOT = Path(__file__).resolve().parents[1]


def _tool():
    spec = importlib.util.spec_from_file_location("phone_app_site", ROOT / "tools" / "phone_app_site.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_the_fixed_page_is_a_test_page_of_lanterna():
    assert phoneapp.SITE.startswith("https://") and phoneapp.SITE.endswith("/app-test/")
    assert "github.io/lanterna/" in phoneapp.SITE


def test_the_window_shows_the_fixed_page_and_the_tunnel_under_it(pa):  # noqa: F811
    api, cf, nt = pa
    st = _on(api)
    assert st["site"] == phoneapp.SITE and st["url"] == URL
    js = (ROOT / "src/lanterna/ui/app.js").read_text("utf-8")
    assert "esc(st.site || st.url)" in js and "copyText(st.site || st.url)" in js
    assert "If that page doesn't open, use this computer's own address" in js
    tui = (ROOT / "src/lanterna/tui.py").read_text("utf-8")
    assert "st.get('site') or st['url']" in tui


def test_the_link_sent_to_the_phone_is_the_fixed_page(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    _on(api)
    sent = []
    monkeypatch.setattr(api.phone, "topic", lambda: "lanterna-x")
    monkeypatch.setattr(api.phone, "_ntfy", lambda title, text, force_text=False: sent.append(text) or True)
    assert api.phone_app.send_link()["ok"] and sent == [phoneapp.SITE]


def test_without_a_fixed_page_the_tunnel_address_is_used(pa, monkeypatch):  # noqa: F811
    api, cf, nt = pa
    monkeypatch.setattr(phoneapp, "SITE", "")
    st = _on(api)
    sent = []
    monkeypatch.setattr(api.phone, "topic", lambda: "lanterna-x")
    monkeypatch.setattr(api.phone, "_ntfy", lambda title, text, force_text=False: sent.append(text) or True)
    assert st["site"] == "" and api.phone_app.send_link()["ok"] and sent == [URL]


def test_the_page_holds_only_the_apps_files_and_its_words(tmp_path):
    names = _tool().build(tmp_path)
    assert sorted(names) == sorted(p.name for p in tmp_path.iterdir())
    assert set(names) <= {"index.html", "app.js", "style.css", "sw.js", "manifest.webmanifest", "icon.svg",
                          "icon-192.png", "icon-512.png", "apple-touch-icon.png", "strings.json"}
    words = json.loads((tmp_path / "strings.json").read_text("utf-8"))
    assert set(words) == set(i18n.LANGS)
    assert words["uk"]["Pair"] != "Pair" and set(words["uk"]) == set(phoneapp.STRINGS)
    # the service worker keeps every file of the page, so the icon opens without the network
    sw = (tmp_path / "sw.js").read_text("utf-8")
    kept = set(re.findall(r'"([^"]+\.[a-z]+)"', sw.split("const FILES", 1)[1].split("];", 1)[0]))
    assert kept <= set(names)


def test_search_engines_are_told_to_leave_it_out():
    html = (ROOT / "src/lanterna/phone_app/index.html").read_text("utf-8")
    assert '<meta name="robots" content="noindex, nofollow">' in html


def test_the_page_finds_the_computer_by_the_code_alone():
    js = (ROOT / "src/lanterna/phone_app/app.js").read_text("utf-8")
    # from the fixed page the computer isn't at the page's own address: the code's ntfy topic says where it is
    assert "fromNtfy(NTFY, await pairTopic(code))" in js
    html = (ROOT / "src/lanterna/phone_app/index.html").read_text("utf-8")
    assert "connect-src 'self' https:" in html


def test_the_new_words_are_in_every_language():
    key = "If that page doesn't open, use this computer's own address (it changes each time Lanterna starts):"
    for lang in i18n.LANGS:
        if lang != "en":
            assert i18n.t(key, lang) != key, lang
