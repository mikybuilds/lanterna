"""Round 186 (1.1.12b22): how a broken-off answer looks. The words that came stay without a half-written mark, in
the window and on the phone; the phone's message box has no scroll bar at its rounded edge; the demo shows it."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "src" / "lanterna" / "ui" / "app.js"
PHONE = ROOT / "src" / "lanterna" / "phone_app"


def test_the_window_cleans_the_kept_words():
    assert "md(streamTail(text_))" in UI.read_text(encoding="utf-8")


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
@pytest.mark.parametrize("raw, kept", [
    ("Що:\n\n1. **Кеш від", "Що:\n\n1. Кеш від"), ("a\n- ", "a"), ("**Так**", "**Так**"), ("C++", "C++"),
    ("План:\n\n2.", "План:"),
])
def test_the_phone_cleans_the_kept_words(raw, kept):
    src = (PHONE / "app.js").read_text(encoding="utf-8")
    fn = re.search(r"function cutTail[\s\S]*?\r?\n}\r?\n", src).group(0)
    import json
    out = subprocess.run(["node", "-e", fn + f"process.stdout.write(JSON.stringify(cutTail({json.dumps(raw)})))"],
                         capture_output=True, text=True, encoding="utf-8").stdout
    assert json.loads(out) == kept
    assert "md(cutTail(text))" in src


def test_the_phone_box_has_no_scroll_bar():
    css = (PHONE / "style.css").read_text(encoding="utf-8")
    assert ".compose .field { scrollbar-width: none; }" in css and ".compose .field::-webkit-scrollbar" in css


def test_the_demo_takes_what_the_window_sends():
    demo = (ROOT / "tools" / "ui_demo.py").read_text(encoding="utf-8")       # (it reads its arguments on import)
    assert 'def send(self, tid: int, text: str, files=None, again: bool = False, where: str = "", *rest)' in demo
    assert "обірв|break" in demo


def test_a_cancelled_macos_run_doesnt_stop_a_version():
    wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    win = wf[wf.index("\n  windows:"):]
    assert "if: ${{ !cancelled() && needs.screens.result == 'success' }}" in win[:600]
    assert "timeout-minutes: 30" in wf[:wf.index("\n  screens:")]
    rep = (ROOT / "tools" / "ci_report.py").read_text(encoding="utf-8")
    assert "runs.append((label, read_junit(Path(path))))" in rep      # a required run without results still fails
