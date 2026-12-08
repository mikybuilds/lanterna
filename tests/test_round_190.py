"""Round 190 (1.1.12b27): a look at a file before it is sent (a photo, a text file to change, the text the model
reads from a document); backups keep the settings and offer them back; a quick self-check when Lanterna starts
(the chats file, backups); big Google Drive uploads go in parts and carry on after a broken connection."""
import base64
import io
import json
import time
import zipfile
from pathlib import Path

import httpx
import pytest

from lanterna import backup, doctor, files, gui, keys, phoneapp, sync
from lanterna.store import Store

ROOT = Path(__file__).resolve().parents[1]
UI = (ROOT / "src" / "lanterna" / "ui" / "app.js").read_text(encoding="utf-8")
PHONE = (ROOT / "src" / "lanterna" / "phone_app" / "app.js").read_text(encoding="utf-8")
VAULT: dict = {}


@pytest.fixture(autouse=True)
def vault(monkeypatch):
    VAULT.clear()
    monkeypatch.setattr(keys, "stored_key", lambda n: VAULT.get(n, ""))
    monkeypatch.setattr(keys, "set_key", lambda n, v: VAULT.__setitem__(n, v))
    monkeypatch.setattr(keys, "delete_key", lambda n: VAULT.pop(n, None))
    monkeypatch.setattr(keys, "get_key", lambda n: None)


def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    tmp_path.mkdir(parents=True, exist_ok=True)
    api = Api(store=Store(tmp_path / "t.db"), scheduler=False)
    api.settings.backup_dir = str(tmp_path / "backups")
    return api


def _docx(*paras: str) -> bytes:
    b = io.BytesIO()
    body = "".join(f"<w:p><w:r><w:t>{p}</w:t></w:r></w:p>" for p in paras)
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/'
                   f'wordprocessingml/2006/main"><w:body>{body}</w:body></w:document>')
    return b.getvalue()


# ---------------------------------------------------------------- a look at a file before it goes
def test_a_document_shows_the_text_the_model_reads(tmp_path, monkeypatch):
    r = files.doc_preview("plan.docx", _docx("Тиждень 5 з 6", "Понеділок: присідання"))
    assert r == {"ok": True, "text": "Тиждень 5 з 6\nПонеділок: присідання\n", "chars": 36, "cut": False}
    long = files.doc_preview("big.docx", _docx("x" * 70_000))
    assert long["cut"] and len(long["text"]) == files.PREVIEW_LIMIT and long["chars"] > files.PREVIEW_LIMIT
    api = _api(tmp_path, monkeypatch)
    assert api.file_preview("plan.docx", base64.b64encode(_docx("Привіт")).decode())["text"] == "Привіт\n"
    assert api.file_preview("broken.docx", base64.b64encode(b"not a zip").decode())["ok"] is False


def test_a_scanned_pdf_says_it_goes_as_pictures(monkeypatch):
    monkeypatch.setattr(files, "_pdf_text", lambda data: "  \n")
    assert files.doc_preview("scan.pdf", b"%PDF-1.4 ...") == {"ok": True, "scan": True, "chars": 0}


def test_the_window_has_the_look_and_the_editor():
    assert {"file_preview", "backup_restore_settings", "startup_check"} <= gui.METHODS
    for piece in ("async function previewFile(f)", 'class="file-open" data-o=', 'class="file-thumb"', "f.orig = { data: f.data, size: f.size }",
                  'api.file_preview(f.name, f.data)', "EDIT_MAX", 'class="mf-thumb"', "checkOnStart", "api.backup_restore_settings()"):
        assert piece in UI, piece
    for s in ("Look at it before sending", "Remove from the message", "This is the text the model reads from this file.",
              "Bring back the settings", "And {n} more."):
        assert f'"{s}": {{ uk: ' in UI, s
        for lang in ("de", "es", "fr", "pl"):
            assert s in json.loads((ROOT / "src" / "lanterna" / "locale" / f"{lang}.json").read_text(encoding="utf-8")), (s, lang)


def test_the_phone_has_the_look_too():
    for piece in ("function lookAt(f)", "data-look=", 'id="look-text"', "if (!f.orig) f.orig = f.data;"):
        assert piece in PHONE, piece
    assert {"Look at it before sending", "changed", "There is no preview for this kind of file."} <= set(phoneapp.STRINGS)


# ---------------------------------------------------------------- settings in backups
def test_a_backup_keeps_the_settings_but_nothing_of_this_computer(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    s = api.settings
    s.lang, s.name, s.theme, s.models, s.agent_cap = "uk", "Mia", "light", {"groq": "llama"}, 5
    s.tg_chat, s.work_dir = 12345, "C:/projects"
    r = api.backup_set_password("довгий пароль 42")
    snap = backup.read(Path(r["path"]).read_bytes())
    kept = snap["settings"]
    assert kept["lang"] == "uk" and kept["models"] == {"groq": "llama"} and kept["agent_cap"] == 5
    for mine in ("backup_dir", "backup_last", "work_dir", "tg_chat", "chat_dirs", "phone_app", "onboarded", "keys_at"):
        assert mine not in kept


def test_restoring_offers_the_settings_and_brings_them_back_checked(tmp_path, monkeypatch):
    old = _api(tmp_path / "old", monkeypatch)
    old.settings.lang, old.settings.theme, old.settings.models, old.settings.agent_quiet_from = "it", "light", {"groq": "llama"}, "22:00"
    blob = Path(old.backup_set_password("довгий пароль 42")["path"]).read_bytes()
    new = _api(tmp_path / "new", monkeypatch)
    VAULT.clear()                                                   # another computer: no key of its own
    r = new.backup_restore("b.lanterna-backup", base64.b64encode(blob).decode(), "довгий пароль 42")
    assert r["ok"] and r["settings"] is True
    assert new.settings.lang == "en"                                # nothing changes by itself
    assert new.backup_restore_settings() == {"ok": True}
    s = new.settings
    assert (s.lang, s.theme, s.models, s.agent_quiet_from) == ("it", "light", {"groq": "llama"}, "22:00")
    assert new.backup_restore_settings()["ok"] is False             # once
    again = new.backup_restore("b.lanterna-backup", base64.b64encode(blob).decode(), "довгий пароль 42")
    assert again["settings"] is False                               # the same settings: nothing to offer


def test_a_wrong_kind_of_value_never_comes_back(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    assert backup.changed_settings(api.settings, {"lang": 5, "agent_cap": True, "models": [], "morning": "yes",
                                                  "backup_dir": "X:/", "tg_chat": 1}) == {}
    assert backup.changed_settings(api.settings, "not a dict") == {}
    api._backup_settings = {"theme": "neon", "hotkey": "rm -rf"}    # the usual checks of Settings still apply
    api.backup_restore_settings()
    assert api.settings.theme != "neon" and api.settings.hotkey != "rm -rf"


# ---------------------------------------------------------------- the self-check at start
def test_check_lanterna_looks_at_the_chats_file_and_backups(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    rows = {c.title: c for c in doctor.run(api, network=False)}
    assert rows["Chats file"].status == "ok" and rows["Backups"].status == "info"
    api.backup_set_password("довгий пароль 42")
    assert {c.title: c for c in doctor.run(api, network=False)}["Backups"].status == "ok"
    api.settings.backup_last = time.time() - 20 * 86400
    assert {c.title: c for c in doctor.run(api, network=False)}["Backups"].status == "warn"
    monkeypatch.setattr(api.store, "quick_check", lambda: "row 3 missing from index")
    bad = {c.title: c for c in doctor.run(api, network=False)}["Chats file"]
    assert bad.status == "fail" and bad.vars["error"] == "row 3 missing from index"
    assert api.store.__class__.quick_check(api.store) == "ok"


def test_the_start_check_says_only_problems_once(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    assert api.startup_check() == {"problems": []}                  # not set up yet: nothing
    api.settings.onboarded, api.settings.lang, api.settings.mode = True, "uk", "local"   # no keys needed
    api.backup_set_password("довгий пароль 42")
    api.settings.backup_last = time.time() - 30 * 86400
    monkeypatch.setattr(api.store, "quick_check", lambda: "malformed")
    real = doctor.run                                               # the key vault is checked apart (CI on Linux has none)
    monkeypatch.setattr(doctor, "run", lambda a, network=True: [c for c in real(a, network) if c.title != "Key vault"])
    got = api.startup_check()["problems"]
    titles = [p["title"] for p in got]
    assert titles == ["Файл розмов", "Резервні копії"] and got[0]["status"] == "fail"
    assert "malformed" in got[0]["detail"]
    assert api.startup_check() == {"problems": []}                  # once a run


# ---------------------------------------------------------------- big Drive uploads in parts
class Session:
    """A resumable upload session that breaks the connection once, in the middle."""

    def __init__(self, total: int, break_at: int = -1):
        self.total, self.got, self.break_at, self.asked = total, bytearray(), break_at, 0

    def __call__(self, req: httpx.Request) -> httpx.Response:
        if "oauth2" in str(req.url):
            return httpx.Response(200, json={"access_token": "at", "expires_in": 3600})
        if req.method in ("POST", "PATCH"):
            assert req.url.params["uploadType"] == "resumable"
            return httpx.Response(200, headers={"location": f"{sync.UPLOAD}/files?upload_id=s1"})
        rng = req.headers["content-range"]
        if rng.startswith("bytes */"):
            self.asked += 1
            return httpx.Response(308, headers={"range": f"bytes=0-{len(self.got) - 1}"} if self.got else {})
        a, b = (int(x) for x in rng.split()[1].split("/")[0].split("-"))
        assert a == len(self.got) and len(req.content) == b - a + 1
        if self.break_at >= 0 and a >= self.break_at:
            self.got += req.content[:3]                              # a little of it got there, then the line broke
            self.break_at = -1
            raise httpx.ConnectError("connection reset")
        self.got += req.content
        if len(self.got) < self.total:
            return httpx.Response(308, headers={"range": f"bytes=0-{len(self.got) - 1}"})
        return httpx.Response(200, json={"id": "f1"})


def _drive(handler) -> sync.Drive:
    return sync.Drive("rt", httpx.Client(transport=httpx.MockTransport(handler)))


def test_a_big_upload_goes_in_parts_and_carries_on_after_a_break(monkeypatch):
    monkeypatch.setattr(sync, "CHUNK", 10)
    monkeypatch.setattr(sync, "RESUMABLE_FROM", 16)
    blob = bytes(range(47))
    s = Session(len(blob), break_at=20)
    d = _drive(s)
    waits = []
    r = d.put_parts(d._session("POST", f"{sync.UPLOAD}/files", {"name": "x"}, "application/octet-stream"), blob, sleep=waits.append)
    assert r.json() == {"id": "f1"} and bytes(s.got) == blob and s.asked == 1 and waits == [1]
    s2 = Session(len(blob))
    assert _drive(s2).upload(blob) == "f1" and bytes(s2.got) == blob     # the sync file uses it when it is big


def test_a_line_that_stays_broken_gives_up(monkeypatch):
    monkeypatch.setattr(sync, "CHUNK", 10)

    def dead(req):
        if "oauth2" in str(req.url):
            return httpx.Response(200, json={"access_token": "at", "expires_in": 3600})
        raise httpx.ConnectError("no network")
    with pytest.raises(sync.SyncError) as e:
        _drive(dead).put_parts(f"{sync.UPLOAD}/files?upload_id=s1", b"x" * 30, sleep=lambda s: None)
    assert e.value.kind == "network"


def test_small_sync_files_go_at_once_as_before(monkeypatch):
    seen = []

    def h(req):
        if "oauth2" in str(req.url):
            return httpx.Response(200, json={"access_token": "at", "expires_in": 3600})
        seen.append(req.url.params.get("uploadType"))
        return httpx.Response(200, json={"id": "f2"})
    assert _drive(h).upload(b"small") == "f2" and seen == ["multipart"]
