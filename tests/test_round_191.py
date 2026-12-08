"""1.1.12b29: notices that lead to their chat and go by themselves; limits that tell the truth.

- A notice about a chat (Lanterna's own message, a regular task, the morning card) opens that chat when clicked, and
  goes once the user has been busy in the window for a while, or opened that chat; reminders stay until closed.
- A model that hung or failed rests too, but its limit isn't used up: the limit bar and Settings → Limits no longer
  show it as "0 left". A model that answers again stops resting at once.
- No guessed "20 a day" for every Gemini model (borrowed from another model): only the number a model named itself,
  and dropped when it keeps answering past it.
- The limits file is written whole (atomic), and a failure goes to the log instead of vanishing.
"""
import datetime as dt
import json
import pathlib
import re

from lanterna import app as app_mod, doctor, errlog, limits
from lanterna.discovery import Candidate
from lanterna.providers import ProviderError
from lanterna.router import Router

UI = pathlib.Path(app_mod.__file__).parent / "ui"
JS = (UI / "app.js").read_text(encoding="utf-8")
CSS = (UI / "style.css").read_text(encoding="utf-8")


class Fake:
    def __init__(self, fail=None):
        self.fail = fail or {}

    def stream_chat(self, model, messages, tools=None, tool_choice="auto"):
        if model in self.fail:
            raise self.fail[model]
        yield f"hi from {model}"

    def close(self):
        pass


def _router(fake, *models):
    return Router([Candidate("gemini", m, 90 - i) for i, m in enumerate(models)], client_for=lambda pid: fake)


# ---------------------------------------------------------------- limits vs. other rests
def test_a_model_that_hung_rests_but_its_limit_is_not_used_up():
    fake = Fake({"slow": ProviderError("timeout", "no answer"), "full": ProviderError("rate", "quota", 429, retry_after=600)})
    r = _router(fake, "slow", "full", "fine")
    assert "hi from fine" in list(r.stream([{"role": "user", "content": "x"}]))
    assert set(r.resting()) == {"gemini/slow", "gemini/full"}
    assert set(r.limited()) == {"gemini/full"}                  # only the one the service refused for its limit
    assert set(r.paused()) == {"gemini/slow"}


def test_a_model_that_answers_again_stops_resting():
    fake = Fake({"a": ProviderError("rate", "quota", 429, retry_after=30)})
    r = _router(fake, "a", "b")
    list(r.stream([{"role": "user", "content": "x"}]))
    assert "gemini/a" in r.limited()
    fake.fail.clear()
    r._until[("gemini", "a")] = 0                               # its time came
    list(r.stream([{"role": "user", "content": "x"}]))
    assert ("gemini", "a") not in r._until and not r.limited()


def test_settings_limits_show_paused_apart(monkeypatch):
    fake = Fake({"slow": ProviderError("timeout", "no answer")})
    r = _router(fake, "slow", "fine")
    list(r.stream([{"role": "user", "content": "x"}]))
    limits.TRACKER.note("gemini", "slow", 200)
    rows = app_mod.Api.limits(type("A", (), {"_router": r})())
    row = next(x for x in rows if x["model"] == "slow")
    assert row["resting"] is None and row["paused"] and row["paused"] > 0


def test_the_doctor_counts_only_models_out_of_their_limit():
    src = pathlib.Path(doctor.__file__).read_text(encoding="utf-8")
    assert "api._router.limited()" in src and "api._router.resting()" not in src


def test_the_limit_bar_uses_only_limit_rests():
    src = pathlib.Path(app_mod.__file__).read_text(encoding="utf-8")
    body = src[src.index("def limit_now"):src.index("def drive_status")]
    assert "self._router.limited()" in body and ".resting()" not in body


# ---------------------------------------------------------------- the counts
def _at(tmp_path):
    now = [dt.datetime(2026, 12, 8, 12, 0, tzinfo=dt.timezone.utc).timestamp()]
    return limits.Limits(tmp_path / "l.json", clock=lambda: now[0]), now


def test_no_borrowed_or_guessed_gemini_limit(tmp_path):
    L, _ = _at(tmp_path)
    L.note("gemini", "gemini-3.5-flash", 429, message="Quota exceeded ... limit: 20, model: gemini-3.5-flash")
    for _ in range(47):
        L.note("gemini", "gemini-3.5-flash-lite", 200)
    c = L.current("gemini", "gemini-3.5-flash-lite")
    assert (c["used"], c["limit"], c["left"]) == (47, None, None)      # not "0 of 20" while it still answers


def test_an_answer_ends_the_rest_and_an_old_number(tmp_path):
    L, _ = _at(tmp_path)
    L.note("gemini", "m", 429, message="limit: 3", retry_after=20 * 3600)
    assert L.rest_until("gemini", "m") > 0 and L.current("gemini", "m")["left"] == 0
    for _ in range(4):
        L.note("gemini", "m", 200)
    assert L.rest_until("gemini", "m") == 0
    c = L.current("gemini", "m")
    assert c["used"] == 4 and c["limit"] is None and not c.get("resting")   # 4 > 3: that number was old
    saved = json.loads((tmp_path / "l.json").read_text(encoding="utf-8"))["models"]["gemini/m"]
    assert "rest_until" not in saved and "limit" not in saved


def test_a_failed_save_is_logged_not_lost(tmp_path, monkeypatch):
    L, _ = _at(tmp_path)
    said = []
    monkeypatch.setattr(errlog, "error", lambda where, exc=None, text="": said.append((where, type(exc).__name__)))
    monkeypatch.setattr(limits.atomic, "write_text", lambda *a, **k: (_ for _ in ()).throw(PermissionError("busy")))
    L.note("groq", "x", 200)
    assert said == [("limits: saving limits.json", "PermissionError")]
    assert L.current("groq", "x")["used"] == 1                         # still counted for this run


def test_a_counting_error_is_logged(monkeypatch):
    from lanterna import providers
    said = []
    monkeypatch.setattr(errlog, "error", lambda where, exc=None, text="": said.append(where))
    monkeypatch.setattr(limits.TRACKER, "note", lambda *a, **k: 1 / 0)
    c = providers.Client(providers.PROVIDERS["groq"], "k")
    c._note("m", type("R", (), {"status_code": 200, "headers": {}})())
    assert said == ["limits: counting a request"]


def test_paused_rows_are_listed(tmp_path):
    L, _ = _at(tmp_path)
    assert [x["model"] for x in L.view(paused={"gemini/q": 120.0})] == []    # never used: nothing to show
    L.note("gemini", "q", 200)
    assert L.view(paused={"gemini/q": 120.0})[0]["paused"] == 120


# ---------------------------------------------------------------- notices in the window
def test_a_notice_about_a_chat_opens_it():
    body = JS[JS.index("function toast("):JS.index("async function watchAlerts")]
    assert "opt.tid" in body and "openThread(opt.tid)" in body and "to-chat" in body
    assert 'e.key === "Enter"' in body                                 # by keyboard too
    w = JS[JS.index("async function watchAlerts"):JS.index("// ---------------------------------------------------------------- state")]
    assert 'label: t("Open")' not in w                                 # the whole notice is the way in now
    assert re.search(r'tid: a\.kind !== "broken" && a\.tid', w) and 'fade: a.kind !== "broken"' in w
    assert ".toast.to-chat { cursor: pointer; }" in CSS


def test_notices_go_after_activity_or_when_their_chat_opens():
    assert "const FADE_AFTER = 20000;" in JS
    f = JS[JS.index("function fadeNotices"):JS.index("function closeNoticesFor")]
    assert "document.hidden" in f and "hasFocus" in f and "el._read" in f   # away or reading it: it waits
    o = JS[JS.index("async function openThread"):JS.index("async function openThread") + 600]
    assert "if (!keep) closeNoticesFor(id);" in o


def test_reminders_still_stay_until_closed():
    w = JS[JS.index("async function watchAlerts"):JS.index("// ---------------------------------------------------------------- state")]
    rem = w[w.index('t("Reminder")'):]
    assert "fade" not in rem[:400]


def test_new_words_are_translated():
    for en in ("Open the chat", "It didn't answer in time lately, so Lanterna asks the others for {t}. Its limit isn't used up."):
        assert f"\n  {json.dumps(en, ensure_ascii=False)}: {{ uk:" in JS
        for lang in ("de", "es", "fr", "pl"):
            d = json.loads((pathlib.Path(app_mod.__file__).parent / "locale" / f"{lang}.json").read_text(encoding="utf-8"))
            assert d.get(en)
