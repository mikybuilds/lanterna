"""Round 174 (1.1.12b9): trust in the repo (step 5 of the 06.12 plan, «Step 5: repo trust»).

The user's choices: macOS tests in CI for information only; a «Get test versions» switch; CONTRIBUTING, a threat
model and how to check a download; and no mentions of the AI tools used to write it («щоб не писало нічого про клода»).
The planted-orders tests are in test_injection.py."""
import importlib.util
import json
import re
import subprocess
from pathlib import Path

from lanterna import i18n, updates
from test_round_172 import _api

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("ci_report", ROOT / "tools" / "ci_report.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)

JUNIT = """<?xml version="1.0" encoding="utf-8"?><testsuites><testsuite name="pytest" errors="0" failures="{f}"
 skipped="0" tests="2" time="3"><testcase classname="tests.test_a" name="test_one" time="1"/>
<testcase classname="tests.test_a" name="test_two" time="1"/></testsuite></testsuites>"""


# ---------------------------------------------------------------- macOS, for information
def test_macos_is_shown_but_never_stops_a_version(tmp_path):
    ok, bad = tmp_path / "ok.xml", tmp_path / "bad.xml"
    ok.write_text(JUNIT.format(f=0), encoding="utf-8")
    bad.write_text(JUNIT.format(f=1), encoding="utf-8")
    out, md = tmp_path / "r.json", tmp_path / "t.md"
    code = ci.main(["--version", "1.1.12b9", "--json", str(out), "--md", str(md), f"Windows={ok}",
                    "--info", f"macOS · Python 3.12={bad}"])
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert code == 0 and rep["all_passed"] and rep["tests"] == 2                  # macOS isn't counted
    assert rep["information_only"][0]["where"] == "macOS · Python 3.12" and rep["information_only"][0]["failed"] == 1
    text = md.read_text(encoding="utf-8")
    assert "| macOS · Python 3.12 (for information) | 2 |" in text and "isn't made for macOS yet" in text


def test_macos_that_never_finished_says_so(tmp_path):
    ok = tmp_path / "ok.xml"
    ok.write_text(JUNIT.format(f=0), encoding="utf-8")
    md = tmp_path / "t.md"
    assert ci.main(["--version", "1.1.12b9", "--md", str(md), f"Windows={ok}",
                    "--info", f"macOS · Python 3.12={tmp_path / 'none.xml'}"]) == 0
    assert "| macOS · Python 3.12 (for information) | — | — | — | — | didn't finish |" in md.read_text(encoding="utf-8")


def test_the_workflow_runs_macos_for_information():
    wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    mac = wf[wf.index("\n  macos:"):wf.index("\n  screens:")]          # its own job: the version never waits for it
    assert "runs-on: macos-latest" in mac and "continue-on-error: true" in mac and "name: junit-macos-latest-3.12" in mac
    assert "macos" not in wf[wf.index("\n  tests:"):wf.index("\n  macos:")]
    assert "needs: [tests, screens]" in wf
    assert '--info "macOS · Python 3.12=results/junit-macos-latest-3.12/junit.xml"' in wf


# ---------------------------------------------------------------- «Get test versions»
def test_the_switch_is_saved_and_used_by_the_update_check(tmp_path, monkeypatch):
    a = _api(tmp_path, monkeypatch)
    assert a.settings.update_tests is None and a.state()["beta"] == updates.beta()
    seen = []
    monkeypatch.setattr(updates, "check", lambda tests=None: (seen.append(tests), {"newer": False, "latest": "1"})[1])
    a.check_update()
    a.save_settings({"update_tests": True})
    a.check_update()
    a.save_settings({"update_tests": False})
    a.check_update()
    assert seen == [None, True, False] and a.settings.update_tests is False


def test_the_switch_is_in_the_window_and_the_terminal_in_every_language():
    js = (ROOT / "src" / "lanterna" / "ui" / "app.js").read_text(encoding="utf-8")
    assert 'id="upd-tests"' in js and "(S.settings.update_tests ?? S.beta)" in js and "update_tests: ut.checked" in js
    tui = (ROOT / "src" / "lanterna" / "tui.py").read_text(encoding="utf-8")
    assert 'id="updtests"' in tui and '"update_tests": ev.value' in tui
    for key in ("Get test versions", "Test versions come before a release, to try new things early. They can have "
                "bugs. Your chats, settings and keys stay as they are."):
        for lang in ("uk", "it", "de", "es", "fr", "pl"):
            assert i18n.t(key, lang) != key, (key, lang)


# ---------------------------------------------------------------- the repo's papers
def test_contributing_the_threat_model_and_checking_a_download():
    contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    for words in ("tests/test_injection.py", "SECURITY.md", "Discussions", "no telemetry"):
        assert words.lower() in contributing.lower(), words
    security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    assert "## Threat model" in security and "## Checking a download" in security
    assert "Get-FileHash" in security and "sha256sum" in security
    assert "The Automatic mode shows no cards at all" in security                 # said plainly, not hidden
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "CONTRIBUTING.md" in readme and "SECURITY.md#threat-model" in readme and "img.shields.io" in readme


def test_no_mentions_of_the_ai_tools_that_helped_write_it():
    """«щоб не писало нічого про клода»: only the CLAUDE.md file name (projects' notes files the coder reads, like
    other tools' AGENTS.md) and a Piper voice that happens to be called so are left."""
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.split()
    left = []
    for f in files:
        p = ROOT / f
        if p.suffix.lower() in (".png", ".ico", ".jpg", ".gif", ".webp", ".exe", ".zip", ".onnx", ".woff2", ".ttf") \
                or not p.is_file() or f == "tests/test_round_174.py":
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if re.search(r"claude|anthropic", line, re.I) and not re.search(r"CLAUDE\.md|\bclaude\b.*piper|piper.*\bclaude\b|"
                                                                            r"[\"']claude[\"']", line):
                left.append(f"{f}:{n}: {line.strip()[:100]}")
    assert left == []
