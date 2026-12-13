"""Round 209 (1.1.12b48): a user's report (13.12) from Windows 10 Enterprise LTSC 1809: the window stayed white with
only the lantern. That Windows comes without Microsoft Edge WebView2, and pywebview then falls back to Internet
Explorer's engine, which can't run the page. Lanterna now looks for WebView2 before the window opens and offers
Microsoft's own installer (its signature checked by Windows) instead of an empty window."""
import sys
from pathlib import Path

import pytest

from lanterna import webview2

SRC = Path(__file__).resolve().parents[1] / "src" / "lanterna"


def test_the_check_runs_before_anything_else_of_the_window():
    src = (SRC / "gui.py").read_text(encoding="utf-8")
    body = src[src.index("def run_window("):]
    assert body.index("webview2.ensure(lang)") < body.index("api = Api()") < body.index("webview.create_window(")
    assert "return 1" in body[body.index("webview2.ensure(lang)"):body.index("api = Api()")]


def test_versions_compare_as_numbers():
    assert webview2._parse("120.0.2210.91") > webview2.MIN_VERSION > webview2._parse("86.0.600.0")
    assert webview2._parse("not a version") == ()


def test_with_webview2_nothing_is_asked(monkeypatch):
    monkeypatch.setattr(webview2, "version", lambda: "131.0.2903.70")
    monkeypatch.setattr(webview2, "_box", lambda *a: pytest.fail("asked"))
    assert webview2.ensure("uk")


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_without_it_the_user_is_asked_and_no_means_the_page(monkeypatch):
    asked, pages = [], []
    monkeypatch.setattr(webview2, "version", lambda: "")
    monkeypatch.setattr(webview2, "_box", lambda text, title, flags: asked.append(text) or 7)     # No
    monkeypatch.setattr(webview2, "_open_page", lambda: pages.append(1))
    monkeypatch.setattr(webview2, "install", lambda: pytest.fail("installed without a yes"))
    assert not webview2.ensure("uk")
    assert "WebView2" in asked[0] and "Windows 10 LTSC" in asked[0] and pages == [1]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_yes_installs_and_the_window_opens(monkeypatch):
    state = {"v": ""}
    monkeypatch.setattr(webview2, "version", lambda: state["v"])
    monkeypatch.setattr(webview2, "_box", lambda *a: 6)                                         # Yes
    monkeypatch.setattr(webview2, "install", lambda: state.update(v="131.0.0.1") or "")
    assert webview2.ensure("en") and state["v"]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_a_failed_install_says_why_in_the_users_language(monkeypatch):
    said = []
    monkeypatch.setattr(webview2, "version", lambda: "")
    monkeypatch.setattr(webview2, "_box", lambda text, title, flags: said.append(text) or 6)
    monkeypatch.setattr(webview2, "install", lambda: "the downloaded file isn't signed by Microsoft")
    monkeypatch.setattr(webview2, "_open_page", lambda: None)
    assert not webview2.ensure("uk")
    assert "не підписаний Microsoft" in said[1] and "Evergreen Bootstrapper" in said[1]


def test_an_unsigned_download_is_never_run(monkeypatch, tmp_path):
    import httpx
    ran = []

    class Resp:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def raise_for_status(self):
            pass

        def iter_bytes(self):
            yield b"MZ not really microsoft"
    monkeypatch.setattr(httpx, "stream", lambda *a, **k: Resp())
    monkeypatch.setattr(webview2, "_signed_by_microsoft", lambda p: False)
    monkeypatch.setattr(webview2.subprocess, "run", lambda *a, **k: ran.append(a))
    assert webview2.install() == "the downloaded file isn't signed by Microsoft" and ran == []


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_windows_checks_the_signature(tmp_path):
    import os
    assert webview2._signed_by_microsoft(Path(os.environ.get("SystemRoot", r"C:\Windows")) / "explorer.exe"), webview2._why[-1:]
    fake = tmp_path / "setup.exe"
    fake.write_bytes(b"MZ" + b"\0" * 200)
    assert not webview2._signed_by_microsoft(fake)
