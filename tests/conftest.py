import os
import tempfile

import pytest

# Between tests (and in a test that removes it on purpose) LANTERNA_HOME still points at a throwaway folder: a
# background thread that outlives its test must never write the real log or limits (1.1.12b29: test errors were
# found in the real logs/lanterna.log)
os.environ["LANTERNA_HOME"] = tempfile.mkdtemp(prefix="lanterna-tests-")


@pytest.fixture(autouse=True)
def _own_data_folder(tmp_path, monkeypatch):
    """Every test gets its own Lanterna data folder (settings, limits, backups), never the real one."""
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("LANTERNA_PROJECTS", str(tmp_path / "projects"))    # never the real Documents/Lanterna projects
    from lanterna import limits
    monkeypatch.setattr(limits, "TRACKER", limits.Limits())


@pytest.fixture(autouse=True)
def _no_real_telegram_bot(monkeypatch):
    """The phone's bot token and ntfy topic live in a dict here, never in (or read from) this computer's real
    secure store."""
    from lanterna import phone
    box = {}
    monkeypatch.setattr(phone, "_vault", {"get": lambda n: box.get(n, ""), "set": lambda n, v: box.__setitem__(n, v),
                                          "drop": lambda n: box.pop(n, None)})


@pytest.fixture(autouse=True)
def _no_background_loops(monkeypatch):
    """The app starts without its background loops (reminders, sync, health): they would outlive the test that
    started them and act in the next tests' data folders (LANTERNA_HOME is read each time), e.g. mark Lanterna as
    open there, so a reminder test found it "open" and showed nothing now and then."""
    from lanterna import app
    init = app.Api.__init__

    def without_loops(self, store=None, scheduler=True):
        init(self, store, scheduler=False)
        # tests written before the modes (24.11) expect a card before every change, as in the "ask" mode
        self.settings.pc_mode = self.settings.browser_mode = "ask"
    monkeypatch.setattr(app.Api, "__init__", without_loops)


@pytest.fixture(autouse=True)
def _log_in_memory(monkeypatch):
    """Lanterna's own error log (errlog) writes nowhere in tests: a file opened in one test's data folder would stay
    open (Windows can't remove the folder) and collect the next tests' errors."""
    import logging
    from lanterna import errlog
    log = logging.getLogger("lanterna.tests")
    log.handlers[:] = [logging.NullHandler()]
    log.propagate = False
    monkeypatch.setattr(errlog, "_log", log)
    monkeypatch.setattr(errlog, "_seen", {})
