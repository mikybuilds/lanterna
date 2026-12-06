"""Round 173 (1.1.12b6): public numbers of each version's tests, from CI (the user's choice: «Публічні тести з CI»,
kept in the repo: TESTS.md, a badge in the README, and the numbers in every release's notes and Lanterna-tests.json).
Nothing comes from anyone's computer: only the tests' JUnit results."""
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("ci_report", ROOT / "tools" / "ci_report.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)

JUNIT = """<?xml version="1.0" encoding="utf-8"?><testsuites><testsuite name="pytest" errors="{e}" failures="{f}"
 skipped="1" tests="4" time="62.5"><testcase classname="tests.test_a" name="test_one" time="1"/>
<testcase classname="tests.test_a" name="test_two" time="1"/><testcase classname="tests.test_b" name="test_three" time="1"/>
<testcase classname="tests.test_b" name="test_four" time="1"><skipped/></testcase></testsuite></testsuites>"""


def _junit(tmp_path, name, f=0, e=0):
    p = tmp_path / name
    p.write_text(JUNIT.format(f=f, e=e), encoding="utf-8")
    return p


def test_the_numbers_of_each_system_and_the_markdown_for_the_notes(tmp_path):
    win, ubu = _junit(tmp_path, "w.xml"), _junit(tmp_path, "u.xml")
    screens = tmp_path / "screens.txt"
    screens.write_text("en: 23 screens, 0 problems\nuk: 23 screens, 0 problems\n", encoding="utf-8")
    out, md = tmp_path / "dist" / "Lanterna-tests.json", tmp_path / "tests.md"
    code = ci.main(["--version", "1.1.12b6", "--json", str(out), "--md", str(md), "--screens", str(screens),
                    "--check", "a scan for keys", "--run", "https://github.com/o/r/actions/runs/7",
                    f"Windows · Python 3.12={win}", f"Ubuntu · Python 3.10={ubu}"])
    rep = json.loads(out.read_text(encoding="utf-8"))
    assert code == 0 and rep["all_passed"] and rep["tests"] == 4 and rep["test_files"] == 2
    assert rep["runs"][0] == {"where": "Windows · Python 3.12", "tests": 4, "passed": 3, "failed": 0, "skipped": 1,
                              "seconds": 62.5}
    assert rep["terminal_screens"] == {"languages": 2, "screens": 46, "problems": 0}
    text = md.read_text(encoding="utf-8")
    assert text.startswith("## Tests of this version\n")             # its own heading: the update card stops there
    assert not any(line.startswith("- ") for line in text.splitlines())   # no "- " lines for the update card to take
    assert "| Ubuntu · Python 3.10 | 4 | 3 | 0 | 1 | 1 min 2 s |" in text and "([the run](https://github.com/o/r/actions/runs/7))" in text
    assert "a scan for keys ✓" in text and "2 languages" in text and "46 screens, 0 problems ✓" in text
    assert "collects nothing from anyone's computer" in text and "/blob/v1.1.12b6/TESTS.md" in text


def test_a_failure_anywhere_says_so(tmp_path):
    ok, bad = _junit(tmp_path, "ok.xml"), _junit(tmp_path, "bad.xml", f=1, e=1)
    assert ci.main(["--version", "1.1.12b6", f"A={ok}", f"B={bad}"]) == 1
    missing = tmp_path / "none.txt"                                   # the screens were asked for but never ran
    assert ci.main(["--version", "1.1.12b6", "--screens", str(missing), f"A={ok}"]) == 1
    sc = tmp_path / "sc.txt"
    sc.write_text("en: 23 screens, 2 problems\n", encoding="utf-8")
    assert ci.main(["--version", "1.1.12b6", "--screens", str(sc), f"A={ok}"]) == 1


def test_the_update_card_never_shows_the_numbers():
    from lanterna import updates
    body = ("## 1.1.12b6 — test version\n\n- **Code mode.** Lanterna codes.\n\n## Tests of this version\n\n"
            "| Where | Tests |\n|---|---:|\n| Windows | 4 |\n")
    assert updates.release_notes(body, "1.1.12b6") == ["Code mode. Lanterna codes."]


def test_every_version_is_built_after_the_tests_on_four_systems():
    wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    jobs = wf.split("\njobs:\n", 1)[1]
    tests, rest = jobs.split("\n  screens:\n", 1)
    screens, windows = rest.split("\n  windows:\n", 1)
    assert "    needs: [tests, screens]\n" in windows
    legs = {("ubuntu-latest", "3.10"), ("ubuntu-latest", "3.12"), ("windows-latest", "3.10")}
    for os_, py in legs:
        assert f'- {{ os: {os_}, python: "{py}",' in tests
        assert f"results\\junit-{os_}-{py}\\junit.xml" in windows          # each leg's results reach the report
    assert "--junitxml=junit.xml" in tests and "name: junit-${{ matrix.os }}-${{ matrix.python }}" in tests
    assert '--junitxml="$env:RUNNER_TEMP/junit-windows-3.12.xml"' in windows and "tools/ci_report.py" in windows and "--md tests.md" in windows
    assert "dist\\Lanterna-tests.json" in windows and "$env:GITHUB_STEP_SUMMARY" in windows
    assert "tui_shots.py --out tui-shots > screens.txt" in screens
    # the secrets scan reads every file in the repo: the results (full of the tests' fake keys) never sit there before it
    assert windows.index("scan_secrets.py") < windows.index("actions/download-artifact")


def test_tests_md_and_the_readme_tell_it_plainly():
    tests_md = (ROOT / "TESTS.md").read_text(encoding="utf-8")
    for words in ("no telemetry", "The app itself hasn't been tried on a Mac yet", "CI has no keys, on purpose", "Lanterna-tests.json"):
        assert words in tests_md, words
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "actions/workflows/release.yml/badge.svg" in readme and "[TESTS.md](TESTS.md)" in readme
