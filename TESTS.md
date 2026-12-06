# How Lanterna is tested

Every version of Lanterna, test versions too, is built only after all its tests pass on four systems:
Windows with Python 3.10 and 3.12, and Ubuntu with Python 3.10 and 3.12. If one test fails on any of them, there is
no release. The tests also run on macOS, for information only (Lanterna isn't made for macOS yet).

**The numbers of each version** are at the end of its [release notes](../../releases), under «Tests of this
version»: how many tests ran on each system, how many passed, failed or were skipped, how long it took, and the
other checks. The same numbers are in the file `Lanterna-tests.json` attached to the release, and the run itself
is linked there, with every line of its output.

These numbers come only from the tests on GitHub's computers. Lanterna collects nothing from the computers it
runs on: there is no telemetry and no usage statistics.

## What the tests are

- About 1,600 tests in `tests/`, run with `pytest`. They need no internet, no keys and no models: the online
  models, Ollama, Google Drive, GitHub, mail and the other services are replaced by fakes that answer the way the
  real ones do (including their errors and limits), and every test gets its own empty data folder, never a real one.
- They cover what Lanterna does with an answer, not only small functions: a whole message going through the app
  (the model calls a tool, a card waits for Confirm, the answer is saved), the safety rules (what always needs a
  card, what is never done, what never goes to a model), the window's texts in every language, and old bugs: a
  fixed bug usually gets a test of its own, so it can't come back unnoticed.

## What runs before each version

| Check | Where |
|---|---|
| All the tests | Windows · Python 3.10 and 3.12, Ubuntu · Python 3.10 and 3.12 |
| A scan of every file and the whole git history for keys, e-mails and personal paths | Windows |
| Every screen of the terminal app in all 7 languages opens with no error and no untranslated text | Ubuntu |
| The built `Lanterna.exe` starts and checks itself: its libraries, the window's files, the Chrome extension's files, encryption for sync and backups, reading PDFs | Windows |

On every push to `main` (each release) the [tests workflow](../../actions/workflows/ci.yml) also follows the
README's Linux steps on clean Ubuntu 22.04 and 24.04: `pipx install`, the `lanterna` command, the app menu
entry, the terminal app starting, and `pipx upgrade` picking up a newer version.

## What the tests don't check

Said plainly, so nobody reads more into the numbers than is there:

| Not checked automatically | How it is checked instead |
|---|---|
| Real answers from real models (Groq, Gemini and the others) | CI has no keys, on purpose. New features that depend on a model are tried by hand with a few real requests before the version comes out. |
| Local models through Ollama | Fakes in the tests; tried by hand on a Windows PC with Ollama. |
| The window itself (clicks, how it looks) | The tests check the window's code and test the app's functions behind every button. The window is looked at by hand in a demo with made-up chats (`tools/ui_demo.py`), not clicked through by a robot. |
| The Chrome extension in a real Chrome | By hand, in a separate test Chrome. |
| Installing with Setup.exe, and updating by files over the internet | By hand on a Windows PC. CI builds the installer and checks the program inside it. |
| Downloading voices (Piper) and speech recognition (whisper.cpp) | By hand. |
| Real accounts (Gmail, Google Drive, GitHub, Home Assistant, calendars) | Never in CI. The tests use fakes of these services. |
| Linux other than Ubuntu | Fedora by hand on a laptop, not for every version. |
| macOS | The tests run on macOS too, for information only: a failure there doesn't stop a version. The app itself hasn't been tried on a Mac yet. |

## Run them yourself

```bash
pip install -e ".[dev]"
python -m pytest -q                       # all the tests: no network, no keys
python tools/scan_secrets.py --history    # keys, e-mails and personal paths
python tools/tui_shots.py                 # every terminal screen in every language, as SVG pictures
```
