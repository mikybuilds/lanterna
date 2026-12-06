"""The public numbers of one version's tests, from the CI runs (JUnit XML that pytest writes with --junitxml).

    python tools/ci_report.py --version 1.1.12b6 --json dist/Lanterna-tests.json \
        "Windows · Python 3.12=junit-windows-3.12.xml" "Ubuntu · Python 3.10=junit-ubuntu-3.10.xml" \
        --check "Secrets scan of every file and the whole history" --screens screens.txt --run <url>

Prints a Markdown block for the release notes and the run's summary page; writes the same numbers as JSON.
Only the tests' results go in: nothing comes from anyone's computer (Lanterna has no telemetry).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from lanterna import HOMEPAGE  # noqa: E402


def read_junit(path: Path) -> dict:
    """{"tests", "passed", "failed", "skipped", "seconds", "ids"} of one pytest run."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    tests = failed = skipped = 0
    seconds = 0.0
    ids = set()
    for s in suites:
        tests += int(s.get("tests", 0))
        failed += int(s.get("failures", 0)) + int(s.get("errors", 0))
        skipped += int(s.get("skipped", 0))
        seconds += float(s.get("time", 0) or 0)
        for c in s.iter("testcase"):
            ids.add(f"{c.get('classname', '')}::{c.get('name', '')}")
    return {"tests": tests, "passed": tests - failed - skipped, "failed": failed, "skipped": skipped,
            "seconds": round(seconds, 1), "ids": ids}


def read_screens(path: Path) -> dict:
    """tools/tui_shots.py's lines "uk: 23 screens, 0 problems" → {"languages", "screens", "problems"}."""
    langs, screens, problems = 0, 0, 0
    for m in re.finditer(r"^(\w+): (\d+) screens, (\d+) problems", path.read_text(encoding="utf-8", errors="replace"), re.M):
        langs, screens, problems = langs + 1, screens + int(m[2]), problems + int(m[3])
    return {"languages": langs, "screens": screens, "problems": problems}


def _time(s: float) -> str:
    m, s = divmod(int(round(s)), 60)
    return f"{m} min {s} s" if m else f"{s} s"


def report(version: str, runs: list[tuple[str, dict]], checks: list[str], screens: dict | None, run_url: str,
           commit: str = "", now: dt.datetime | None = None, info: list[tuple[str, dict | None]] = ()) -> dict:
    """info: systems shown for information only (macOS): their failures don't stop a version; None = no results."""
    ids = set().union(*(r["ids"] for _, r in runs)) if runs else set()
    return {
        "version": version, "commit": commit, "run": run_url,
        "date": (now or dt.datetime.now(dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tests": len(ids), "test_files": len({i.split("::")[0] for i in ids}),
        "runs": [{"where": label, **{k: v for k, v in r.items() if k != "ids"}} for label, r in runs],
        "information_only": [{"where": label, **({k: v for k, v in r.items() if k != "ids"} if r else {"finished": False})}
                             for label, r in info],
        "all_passed": all(r["failed"] == 0 for _, r in runs) and (not screens or screens["problems"] == 0),
        "checks": checks, "terminal_screens": screens or {},
    }


def markdown(rep: dict) -> str:
    run = f" ([the run]({rep['run']}))" if rep["run"] else ""
    lines = ["## Tests of this version", "",
             f"GitHub Actions ran {rep['tests']} tests from {rep['test_files']} files on every system below before "
             f"this version was built{run}. "
             "These numbers come only from the tests: Lanterna collects nothing from anyone's computer.", "",
             "| Where | Tests | Passed | Failed | Skipped | Time |", "|---|---:|---:|---:|---:|---:|"]
    for r in rep["runs"]:
        lines.append(f"| {r['where']} | {r['tests']} | {r['passed']} | {r['failed']} | {r['skipped']} | {_time(r['seconds'])} |")
    for r in rep.get("information_only") or []:
        where = f"{r['where']} (for information)"
        lines.append(f"| {where} | {r['tests']} | {r['passed']} | {r['failed']} | {r['skipped']} | {_time(r['seconds'])} |"
                     if r.get("finished", True) else f"| {where} | — | — | — | — | didn't finish |")
    if rep.get("information_only"):
        lines += ["", "A version comes out only when every test passes on Windows and Ubuntu. Lanterna isn't made for "
                  "macOS yet: its row is there to show what would break, and a failure there doesn't stop a version."]
    extra = [f"{c} ✓" for c in rep["checks"]]
    sc = rep.get("terminal_screens") or {}
    if sc.get("screens"):
        langs = f"{sc['languages']} languages" if sc["languages"] != 1 else "1 language"
        extra.append(f"every screen of the terminal app in {langs} opens with no error and no "
                     f"untranslated text: {sc['screens']} screens, {sc['problems']} problems" + (" ✓" if not sc["problems"] else ""))
    if extra:
        lines += ["", "Also checked: " + "; ".join(extra) + "."]
    lines += ["", f"What the tests don't check (real models, Chrome, macOS…): [TESTS.md]({HOMEPAGE}/blob/v{rep['version']}/TESTS.md)."]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="*", help='"label=junit.xml"')
    ap.add_argument("--info", action="append", default=[], help='"label=junit.xml" shown for information only')
    ap.add_argument("--version", required=True)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path, help="write the Markdown here too (UTF-8, whatever the console's encoding)")
    ap.add_argument("--check", action="append", default=[])
    ap.add_argument("--screens", type=Path)
    ap.add_argument("--run", default="")
    ap.add_argument("--commit", default="")
    a = ap.parse_args(argv)
    runs = []
    for item in a.runs:
        label, _, path = item.rpartition("=")
        runs.append((label, read_junit(Path(path))))
    info = []
    for item in a.info:
        label, _, path = item.rpartition("=")
        try:
            info.append((label, read_junit(Path(path))))
        except (OSError, ET.ParseError):                       # its tests never finished: shown, not counted
            info.append((label, None))
    screens = read_screens(a.screens) if a.screens and a.screens.exists() else None
    rep = report(a.version, runs, a.check, screens, a.run, a.commit, info=info)
    if a.screens and not (screens and screens["languages"]):         # asked for, but the screens never ran
        rep["all_passed"] = False
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(rep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = markdown(rep)
    if a.md:
        a.md.write_text(md, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(md)
    return 0 if rep["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
