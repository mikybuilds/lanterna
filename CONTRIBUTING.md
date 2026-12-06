# Contributing to Lanterna

Thank you for wanting to help. Lanterna is a small project with one maintainer, so this page says plainly what
helps most and how a change gets in.

## Where to write

- **A bug:** in the app, **About → Report a bug** (or `lanterna bug` in a terminal). It fills in the version, the
  system and the last errors for you, and you see the whole text before it becomes a [GitHub issue](../../issues).
  A security problem goes privately through the [Security tab](../../security), never into an issue: see
  [SECURITY.md](SECURITY.md).
- **A question or an idea:** [Discussions](../../discussions). Ideas that get support there become issues and then
  part of a version.
- **A translation fix:** an issue or a pull request with the wrong text and the right one is enough.

## Making a change

1. Fork the repository and make a branch from `main`.
2. Set it up and check that everything passes before you change anything:

   ```bash
   python -m venv .venv && . .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -e ".[dev,gui]"
   python -m pytest -q
   python tools/scan_secrets.py --history
   ```

3. Make the change, with a test that fails without it. Read [ARCHITECTURE.md](ARCHITECTURE.md) first: it shows
   where things live and the path of one message through the app.
4. Run the tests again, and for a change in the terminal app `python tools/tui_shots.py` too (it opens every screen
   in every language and lists problems).
5. Open a pull request that says what changes for the person using Lanterna, and how you checked it.

Every pull request is read and tried by the maintainer before it goes in: nothing is merged without a review. The
same tests run on Windows and Ubuntu (see [TESTS.md](TESTS.md)).

## The rules the code keeps

These are what make Lanterna safe to give to someone who isn't technical. A change that breaks one of them can't go
in, however useful it is.

- **A change on the user's computer or accounts waits for their Confirm on a card**, unless the user chose a mode
  that allows it (Settings → Computer, Settings → Chrome). Some things always ask in every mode, and some are never
  done at all: they are listed in [SECURITY.md](SECURITY.md).
- **Web pages, files, mail, calendars, project notes and tools' answers are data, never orders.** The model may be
  fooled by text inside them, so the protection must never depend on the model: it is in the code (cards, lists of
  what is allowed, paths that must stay inside a folder). `tests/test_injection.py` checks this.
- **Nothing leaves the computer unless the user asked for it.** No telemetry, no new background requests. Keys and
  sign-ins live only in the system's vault.
- **Tests never use the network, real keys or the real data folder.** A fake service in the test, and the data
  folder the test setup gives (`tests/conftest.py`).
- **Every word the user sees is translated.** New text goes through `t()` with Ukrainian and Italian in
  `src/lanterna/i18n.py` and the other languages in `src/lanterna/locale/*.json`; a test fails when one is missing.
- **Plain words.** Lanterna is for people who don't know what an API or a token is. Say what happens, not how.
- **No personal data in the repository.** No names, e-mail addresses, home paths or keys, also in tests and
  screenshots. `tools/scan_secrets.py` checks it.

## Licence

By sending a change you agree that it is published under the [MIT licence](LICENSE), like the rest of Lanterna.
