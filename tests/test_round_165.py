"""Round 165 (1.1.11b17): updates by files, and a helper saved from what the user describes in the chat.

Updates: on Windows the release lists every file of the program with its SHA-256 (Lanterna-<v>-files.json), and
Lanterna takes only the files that changed out of the release's portable zip, in parts (HTTP ranges), checks each
one, swaps them in (the old ones are moved aside, so a failed step puts everything back) and starts again. No
installer and no Windows permission prompt. Lanterna's own code is kept as .py files next to the program (not in
Lanterna.exe), so a usual update is a few files. A test version is offered test versions too. When it has to use
the installer and the copy was installed for all users, Setup gets /ALLUSERS (without it it stopped with nothing
installed, while Lanterna had already closed itself) and Lanterna waits for Windows' permission instead of quitting.

Helpers: "you are a professional coach who…" in a chat makes helper_save keep that as one of the user's helpers
(a short name, the instructions made clearer) and pick it for the chat; adding details changes the same helper.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import httpx
import pytest

from lanterna import HOMEPAGE, i18n, keys, roles, tools, updates
from lanterna.store import Store

ROOT = Path(__file__).parents[1]
SRC = ROOT / "src" / "lanterna"
JS = (SRC / "ui" / "app.js").read_text(encoding="utf-8")
sys.path.insert(0, str(ROOT / "tools"))
import update_pack  # noqa: E402

V = "9.9.9b2"
BASE = f"{HOMEPAGE}/releases/download/v{V}/"


# ---------------------------------------------------------------- a program folder, its next version and a server
def _write(root: Path, files: dict):
    for rel, data in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)


OLD = {"Lanterna.exe": b"MZ old exe" * 500, "_internal/python312.dll": b"dll" * 4000,
       "_internal/lanterna/app.py": b"print('old')\n", "_internal/lanterna/gone.py": b"x = 1\n",
       "_internal/lanterna/ui/app.js": b"old js" * 300}
NEW = {"Lanterna.exe": b"MZ old exe" * 500, "_internal/python312.dll": b"dll" * 4000,
       "_internal/lanterna/app.py": b"print('new')\n" * 7, "_internal/lanterna/added.py": b"y = 2\n",
       "_internal/lanterna/ui/app.js": b"new js!" * 300}


def _release(tmp_path):
    """The old version installed in app/ (with its own list), the new one built in build/: (app, list bytes, zip bytes)."""
    old, new, app = tmp_path / "old" / "Lanterna", tmp_path / "build" / "Lanterna", tmp_path / "app"
    _write(old, OLD)
    _write(new, NEW)
    assert update_pack.main(str(old), "9.9.9b1") == 0
    assert update_pack.main(str(new), V) == 0
    _write(app, {rel: (old / rel).read_bytes() for rel in update_pack.files_of(old)})
    (app / updates.FILES_LIST).write_bytes((old / updates.FILES_LIST).read_bytes())
    lst = (tmp_path / "build" / f"Lanterna-{V}-files.json").read_bytes()
    z = (tmp_path / "build" / f"Lanterna-{V}-portable-windows.zip").read_bytes()
    return app, lst, z


def _info(lst: bytes, z: bytes, **over):
    names = {"list": updates.files_name(V), "zip": updates.zip_name(V)}
    info = {"latest": V, "newer": True,
            "assets": {n: BASE + n for n in names.values()},
            "digests": {names["list"]: "sha256:" + hashlib.sha256(lst).hexdigest()},
            "sizes": {names["zip"]: len(z), names["list"]: len(lst)}}
    info.update(over)
    return info


class Server:
    """The release page: the list whole, the zip in parts (or only whole, when ranges=False)."""

    def __init__(self, lst: bytes, z: bytes, ranges: bool = True):
        self.lst, self.z, self.ranges, self.seen = lst, z, ranges, []

    def __call__(self, req: httpx.Request) -> httpx.Response:
        name = str(req.url).rsplit("/", 1)[-1]
        rng = req.headers.get("range", "")
        self.seen.append((name, rng))
        if name.endswith("-files.json"):
            return httpx.Response(200, content=self.lst)
        if not name.endswith(".zip"):
            return httpx.Response(404)
        m = re.fullmatch(r"bytes=(\d+)-(\d+)", rng)
        if not (self.ranges and m):
            return httpx.Response(200, content=self.z)
        a, b = int(m.group(1)), int(m.group(2))
        return httpx.Response(206, content=self.z[a:b + 1])


def _updater(srv, tmp_path, **kw):
    started, quit_ = [], []
    u = updates.Updater(transport=httpx.MockTransport(srv), restart=lambda app: started.append(app),
                        quit_app=lambda: quit_.append(1), folder=tmp_path / "tmp", **kw)
    return u, started, quit_


def _tree(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()
            and not p.relative_to(root).as_posix().startswith(updates.STAGE + "/")}


# ---------------------------------------------------------------- the list and the zip the release carries
def test_the_pack_lists_every_file_and_the_zip_is_the_same_each_time(tmp_path):
    root = tmp_path / "Lanterna"
    _write(root, NEW)
    (root / "_internal" / "lanterna" / "__pycache__").mkdir()
    (root / "_internal" / "lanterna" / "__pycache__" / "app.cpython-312.pyc").write_bytes(b"cache")
    assert update_pack.main(str(root), V) == 0
    listing = updates.read_list((root / updates.FILES_LIST).read_bytes())
    assert set(listing) == set(NEW)                                  # not the cache, not the list itself
    assert listing["_internal/lanterna/app.py"] == (hashlib.sha256(NEW["_internal/lanterna/app.py"]).hexdigest(),
                                                    len(NEW["_internal/lanterna/app.py"]))
    z1 = (tmp_path / f"Lanterna-{V}-portable-windows.zip").read_bytes()
    with zipfile.ZipFile(tmp_path / f"Lanterna-{V}-portable-windows.zip") as zf:
        names = zf.namelist()
        assert updates.FILES_LIST in names and all("\\" not in n for n in names)
        assert zf.read("_internal/lanterna/ui/app.js") == NEW["_internal/lanterna/ui/app.js"]
    assert update_pack.main(str(root), V) == 0
    assert (tmp_path / f"Lanterna-{V}-portable-windows.zip").read_bytes() == z1      # the same bytes again
    assert (tmp_path / f"Lanterna-{V}-files.json").read_bytes() == (root / updates.FILES_LIST).read_bytes()


def test_a_strange_list_is_refused():
    good = {"sha256": "a" * 64, "size": 1}
    for bad in ("../evil.dll", "/abs.dll", "C:/x.dll", "a\\b.dll", "a//b", "./a", "_update/new/x", updates.FILES_LIST, ""):
        with pytest.raises(ValueError):
            updates.read_list(json.dumps({"files": {bad: good}}).encode())
    for bad in ({"sha256": "A" * 64, "size": 1}, {"sha256": "a" * 63, "size": 1}, {"sha256": "a" * 64, "size": -1},
                {"sha256": "a" * 64, "size": True}, "x"):
        with pytest.raises(ValueError):
            updates.read_list(json.dumps({"files": {"a.dll": bad}}).encode())
    with pytest.raises(ValueError):
        updates.read_list(b'{"files": {}}')
    assert updates.read_list(json.dumps({"files": {"_internal/a.dll": good}}).encode()) == {"_internal/a.dll": ("a" * 64, 1)}


def test_the_plan_takes_only_what_changed(tmp_path):
    app, lst, _ = _release(tmp_path)
    take, gone = updates.plan(app, updates.read_list(lst), updates.local_list(app))
    assert take == ["_internal/lanterna/added.py", "_internal/lanterna/app.py", "_internal/lanterna/ui/app.js"]
    assert gone == ["_internal/lanterna/gone.py"]                     # the old list knew it, the new one doesn't
    (app / "_internal" / "user-note.txt").write_text("mine")         # not in either list: never touched
    assert updates.plan(app, updates.read_list(lst), updates.local_list(app))[1] == gone


# ---------------------------------------------------------------- reading the zip in parts
def test_the_zip_is_read_in_parts_and_neighbours_come_together(tmp_path):
    _, lst, z = _release(tmp_path)
    srv = Server(lst, z)
    with httpx.Client(transport=httpx.MockTransport(srv)) as c:
        rz = updates.RemoteZip(c, BASE + updates.zip_name(V), len(z))
        toc = rz.read_toc()
        assert set(NEW) | {updates.FILES_LIST} == set(toc)
        want = ["_internal/lanterna/app.py", "_internal/lanterna/ui/app.js"]
        got = dict(rz.fetch(want))
    assert got == {n: NEW[n] for n in want}
    parts = [r for n, r in srv.seen if n.endswith(".zip")]
    assert len(parts) == 2 and all(r.startswith("bytes=") for r in parts)    # the table, then both files at once
    assert rz.need(want) < len(z) // 2


def test_a_damaged_part_is_never_used(tmp_path):
    _, lst, z = _release(tmp_path)
    bad = bytearray(z)
    with zipfile.ZipFile(tmp_path / "build" / f"Lanterna-{V}-portable-windows.zip") as zf:
        info = zf.getinfo("_internal/lanterna/app.py")
    bad[info.header_offset + 30 + len(info.filename) + 2] ^= 0xFF        # a byte of the packed file
    with httpx.Client(transport=httpx.MockTransport(Server(lst, bytes(bad)))) as c:
        rz = updates.RemoteZip(c, BASE + updates.zip_name(V), len(bad))
        rz.read_toc()
        with pytest.raises(Exception):
            dict(rz.fetch(["_internal/lanterna/app.py"]))


# ---------------------------------------------------------------- the whole update
def test_update_by_files_swaps_the_changed_files_and_starts_again(tmp_path):
    app, lst, z = _release(tmp_path)
    asset = updates.files_asset(_info(lst, z), app=app)
    assert asset["files"] and asset["list"]["sha256"] == hashlib.sha256(lst).hexdigest() and asset["zip"]["size"] == len(z)
    srv = Server(lst, z)
    u, started, quit_ = _updater(srv, tmp_path)
    u.start(asset, "uk", wait=True)
    st = u.status()
    assert st["phase"] == "restarting" and st["error"] == "" and st["files"] == 4, st
    assert started == [app] and quit_ == [1]
    tree = _tree(app)
    assert {k: v for k, v in tree.items() if k != updates.FILES_LIST} == NEW              # gone.py is gone, added.py came
    assert tree[updates.FILES_LIST] == lst                                                 # the next update knows these
    old = app / updates.STAGE / "old"
    assert (old / "_internal" / "lanterna" / "app.py").read_bytes() == OLD["_internal/lanterna/app.py"]
    assert not (old / "Lanterna.exe").exists()                                             # unchanged: left alone
    downloaded = st["total"]
    assert 0 < downloaded < len(z) and st["done"] == downloaded
    assert not any(n.endswith(".exe") for n, _ in srv.seen)                                # no installer at all
    updates.cleanup_app(app)                                                               # the next start
    assert not (app / updates.STAGE).exists() and _tree(app) == tree


def test_without_ranges_it_takes_the_whole_zip(tmp_path):
    app, lst, z = _release(tmp_path)
    u, started, _ = _updater(Server(lst, z, ranges=False), tmp_path)
    u.start(updates.files_asset(_info(lst, z), app=app), wait=True)
    assert u.status()["phase"] == "restarting" and started == [app]
    assert {k: v for k, v in _tree(app).items() if k != updates.FILES_LIST} == NEW
    assert not list((tmp_path / "tmp").glob("*.zip"))                                     # the whole zip is removed


def test_a_wrong_list_or_a_wrong_file_changes_nothing(tmp_path):
    app, lst, z = _release(tmp_path)
    before = _tree(app)
    u, started, quit_ = _updater(Server(lst + b" ", z), tmp_path)                          # the list isn't the release's
    u.start(updates.files_asset(_info(lst, z), app=app), wait=True)
    assert u.status()["phase"] == "error" and "checksum" in u.status()["error"]
    assert _tree(app) == before and not started and not quit_
    # a list whose checksum is right, but a file in the zip that doesn't match it
    lie = json.loads(lst)
    lie["files"]["_internal/lanterna/app.py"]["sha256"] = "0" * 64
    lst2 = json.dumps(lie).encode()
    u, started, quit_ = _updater(Server(lst2, z), tmp_path)
    u.start(updates.files_asset(_info(lst2, z), app=app), wait=True)
    assert u.status()["phase"] == "error" and "damaged" in u.status()["error"]
    assert _tree(app) == before and not started and not quit_
    assert not (app / updates.STAGE / "new").exists()


def test_a_failed_swap_puts_every_file_back(tmp_path, monkeypatch):
    app, lst, z = _release(tmp_path)
    before = _tree(app)
    real, calls = updates.os.replace, []

    def flaky(a, b):
        calls.append((a, b))
        if len(calls) == 5:                                   # in the middle: a file Windows keeps locked
            raise PermissionError("in use")
        return real(a, b)
    monkeypatch.setattr(updates.os, "replace", flaky)
    u, started, quit_ = _updater(Server(lst, z), tmp_path)
    u.start(updates.files_asset(_info(lst, z), app=app), wait=True)
    assert u.status()["phase"] == "error" and "nothing was changed" in u.status()["error"]
    assert _tree(app) == before and not started and not quit_


def test_when_only_the_start_fails_it_says_start_it_again(tmp_path):
    app, lst, z = _release(tmp_path)

    def no_start(app):
        raise OSError("blocked")
    u = updates.Updater(transport=httpx.MockTransport(Server(lst, z)), restart=no_start, quit_app=lambda: None,
                        folder=tmp_path / "tmp")
    u.start(updates.files_asset(_info(lst, z), app=app), wait=True)
    assert u.status()["phase"] == "restart"                                   # updated: "start it again"
    assert {k: v for k, v in _tree(app).items() if k != updates.FILES_LIST} == NEW


def test_when_files_are_offered(tmp_path):
    app, lst, z = _release(tmp_path)
    info = _info(lst, z)
    assert updates.files_asset(info, app=app)
    assert updates.files_asset(info, app=None) is None or updates.app_dir() is not None    # not the Windows build
    assert updates.files_asset({**info, "newer": False}, app=app) is None
    assert updates.files_asset({**info, "digests": {}}, app=app) is None                    # no checksum for the list
    assert updates.files_asset({**info, "sizes": {}}, app=app) is None
    assert updates.files_asset({**info, "assets": {k: "https://example.org/" + k for k in info["assets"]}}, app=app) is None
    assert updates.files_asset(info, app=app, can_write=lambda a: False) is None            # a folder it can't write to
    older = {**info, "assets": {f"Lanterna-Setup-{V}.exe": BASE + f"Lanterna-Setup-{V}.exe"}}
    assert updates.files_asset(older, app=app) is None                                      # a release before b17
    assert updates.writable(app) and not (app / updates.STAGE / "probe.tmp").exists()


# ---------------------------------------------------------------- which releases are offered
def _rel(tag, pre=False):
    return {"tag_name": tag, "prerelease": pre, "draft": False, "body": f"## {tag.lstrip('v')} — x\n\n- one\n- two\n",
            "html_url": f"{HOMEPAGE}/releases/tag/{tag}", "assets": []}


def test_a_test_version_is_offered_test_versions(monkeypatch):
    seen = []

    def h(req):
        seen.append(req.url.path)
        if req.url.path.endswith("/releases"):
            return httpx.Response(200, json=[_rel("v1.1.11b17", True), _rel("v1.1.11b18", True), _rel("v1.1.10"),
                                             {**_rel("v1.1.11b19", True), "draft": True}])
        return httpx.Response(200, json=_rel("v1.1.10"))
    monkeypatch.setattr(updates, "__version__", "1.1.11b17")
    r = updates.check(transport=httpx.MockTransport(h))
    assert seen[-1].endswith("/releases") and r["latest"] == "1.1.11b18" and r["newer"]      # never a draft
    assert r["url"] == f"{HOMEPAGE}/releases/tag/v1.1.11b18"
    monkeypatch.setattr(updates, "__version__", "1.1.10")
    r = updates.check(transport=httpx.MockTransport(h))
    assert seen[-1].endswith("/releases/latest") and r["latest"] == "1.1.10" and not r["newer"]
    assert updates.beta("1.1.11b17") and not updates.beta("1.1.11")
    # a test version's notes: its newest lines are at the end of the Unreleased part
    body = "## 1.1.11b18 — test version\n\n" + "".join(f"- line {i}\n" for i in range(10))
    assert updates.release_notes(body, "1.1.11b18", 3) == ["line 7", "line 8", "line 9"]
    assert updates.release_notes(body.replace("1.1.11b18", "1.1.11"), "1.1.11", 3) == ["line 0", "line 1", "line 2"]


# ---------------------------------------------------------------- the installer, when it has to be used
def test_an_install_for_all_users_asks_windows_and_stays_open_when_refused(tmp_path):
    names = ["VERYSILENT", "SUPPRESSMSGBOXES", "NORESTART", "CLOSEAPPLICATIONS", "RELAUNCH=1", "LANG=uk", "ALLUSERS"]
    assert updates.setup_args("uk", all_users=True) == [chr(47) + n for n in names]
    assert chr(47) + "ALLUSERS" not in updates.setup_args("uk")
    blob = b"MZ setup"
    name = f"Lanterna-Setup-{V}.exe"
    asset = {**updates.setup_asset({"latest": V, "newer": True, "assets": {name: BASE + name},
                                    "digests": {name: "sha256:" + hashlib.sha256(blob).hexdigest()}}), "all_users": True}
    quit_, ran = [], []

    def refused(path, lang, all_users=False):                # Setup stops: Windows' permission wasn't given (code 2)
        ran.append(all_users)
        return subprocess.Popen([sys.executable, "-c", "raise SystemExit(2)"])
    u = updates.Updater(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=blob)), launch=refused,
                        quit_app=lambda: quit_.append(1), folder=tmp_path)
    u.start(asset, "uk", wait=True)
    assert ran == [True] and quit_ == [] and u.status()["phase"] == "error"
    assert "permission" in u.status()["error"]
    env = updates.clean_env()
    assert env["PYINSTALLER_RESET_ENVIRONMENT"] == "1" and not any(k.upper().startswith("_PYI_") for k in env)


def test_the_build_keeps_lanterna_as_files_and_publishes_the_list():
    ps = (ROOT / "packaging" / "build_windows.ps1").read_text(encoding="utf-8")
    assert "--additional-hooks-dir packaging\\hooks" in ps and "tools\\update_pack.py dist\\Lanterna $version" in ps
    assert ps.index("update_pack.py") < ps.index("ISCC.exe")                          # Setup.exe carries the list
    assert ps.index("PYTHONHASHSEED") < ps.index("-m PyInstaller") and "SOURCE_DATE_EPOCH" in ps   # the same build again
    hook = (ROOT / "packaging" / "hooks" / "hook-lanterna.py").read_text(encoding="utf-8")
    assert re.search(r'^module_collection_mode = "py"$', hook, re.M)
    gui = (ROOT / "packaging" / "lanterna_gui.py").read_text(encoding="utf-8")
    assert gui.index("sys.pycache_prefix") < gui.index("from lanterna.gui import main")
    wf = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert '"dist\\Lanterna-$env:VERSION-files.json"' in wf and "Compress-Archive" not in wf
    iss = (ROOT / "packaging" / "lanterna.iss").read_text(encoding="utf-8")
    assert re.search(r'Flags: nowait runasoriginaluser; Check: ShouldRelaunch', iss)
    un = iss[iss.index("[UninstallDelete]"):iss.index("[Files]")]
    assert '"{app}\\_internal"' in un and '"{app}\\_update"' in un


def test_the_new_lanterna_waits_for_the_old_one(monkeypatch):
    from lanterna import gui
    waited = []
    monkeypatch.setattr(updates, "wait_for", lambda pid, timeout=30: waited.append(pid))
    monkeypatch.setattr(gui, "run_window", lambda start_hidden=False: 0)
    assert gui.main(["--after-update", "4242"]) == 0 and waited == [4242]


# ---------------------------------------------------------------- a helper from the chat
def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


COACH = ("Ти професійний тренер зі стажем усе життя, тренував великих бодибілдерів. Складай програми тренувань і "
         "харчування, питай про вагу, зріст і травми.")


def test_a_role_described_in_the_chat_becomes_a_helper(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    tid = api.new_thread()["id"]
    api.actions._local.tid = tid
    tool = api.toolbox.tools["helper_save"]
    out = tool.run(name="Тренер", text=COACH, icon="heart", examples=["Програма на тиждень", "Що їсти після тренування?"])
    hs = api.helpers()
    assert len(hs) == 1 and hs[0]["name"] == "Тренер" and hs[0]["icon"] == "heart" and hs[0]["text"] == COACH
    assert api.chat_role(tid)["role"] == hs[0]["id"] and "«Тренер»" in out and "saved as a new helper" in out
    assert "«Тренер»" in api._instructions(tid)                          # the next answers follow it
    # the user adds details: the same helper is changed, even with another name
    out = tool.run(name="Тренер з бодибілдингу", text=COACH + " Будь суворим.", icon="")
    hs = api.helpers()
    assert len(hs) == 1 and hs[0]["name"] == "Тренер з бодибілдингу" and hs[0]["text"].endswith("Будь суворим.")
    assert "changed" in out
    # another chat with the same name: a second helper, «… 2»
    tid2 = api.new_thread()["id"]
    api.actions._local.tid = tid2
    tool.run(name="Тренер з бодибілдингу", text="Ти тренер з бігу.")
    assert sorted(h["name"] for h in api.helpers()) == ["Тренер з бодибілдингу", "Тренер з бодибілдингу 2"]
    assert api.chat_role(tid)["name"] == "Тренер з бодибілдингу"


def test_a_helper_from_the_chat_has_limits(tmp_path, monkeypatch):
    from lanterna.workspace import WorkError
    api = _api(tmp_path, monkeypatch)
    api.actions._local.tid = api.new_thread(private=True)["id"]                # a private chat keeps nothing
    assert "private chat" in api._helper_from_chat("Кухар", "Ти кухар.") and api.helpers() == []
    api.actions._local.tid = api.new_thread()["id"]
    with pytest.raises(WorkError):
        api._helper_from_chat("", "Ти кухар.")
    with pytest.raises(WorkError):
        api._helper_from_chat("Кухар", "  ")
    for i in range(roles.MAX_HELPERS):
        api.store.save_helper("", **roles.clean_helper({"name": f"H{i}", "text": "x"}))
    with pytest.raises(WorkError, match="most there may be"):
        api._helper_from_chat("Кухар", "Ти кухар.")
    api.actions._local.tid = 0
    with pytest.raises(WorkError):
        api._helper_from_chat("Кухар", "Ти кухар.")


def test_the_tool_comes_when_the_user_describes_a_role():
    rx = tools.GROUPS["roles"]
    for s in ("ти професійний тренер із стажом все життя, ти тренерував великих бодибілдерів",
              "Ти мій особистий кухар", "будь моїм вчителем англійської", "уяви, що ти юрист",
              "You are a professional coach who trained bodybuilders", "act as my strict English teacher",
              "Sei un cuoco esperto", "Du bist ein strenger Lehrer", "Eres mi entrenador", "Tu es mon coach",
              "Jesteś moim trenerem", "ты опытный психолог"):
        assert rx.search(s), s
    for s in ("яка погода в Києві?", "translate this into Italian", "what time is it", "ти можеш відкрити файл?"):
        assert not rx.search(s), s


def test_the_window_shows_the_saved_helper():
    assert "madeHelper(bot, roleWas)" in JS and 'String(s).includes("👤")' in JS
    body = JS[JS.index("async function madeHelper"):JS.index("async function paintRole")]
    assert "helperDialog(" in body and "announce(" in body and "loadHelpers()" in body
    css = (SRC / "ui" / "style.css").read_text(encoding="utf-8")
    assert ".made-helper {" in css
    assert ".msg.bot .body > .follow, .msg.bot .body > .made-helper { order: 1; }" in css


WINDOW_STRINGS = [
    "Lanterna downloads only the files that changed, checks each one, puts them in place and opens again by itself. Your chats, settings and keys stay as they are.",
    "Lanterna downloads the update, checks it and installs it over this version. Lanterna is installed for all users here, so Windows asks for permission: choose Yes. Then Lanterna opens again. Your chats, settings and keys stay as they are.",
    "Checking which files changed…", "Done. Lanterna opens again…",
    "Windows asks for permission to install: choose Yes. Lanterna will close and open again.",
    "Downloading the changed files… {done} of {total} MB",
    "Saved as your helper «{name}» and picked for this chat.", "Your helper «{name}» is changed and picked for this chat."]


def test_every_new_string_is_translated():
    body = JS[JS.index("const STR = {"):JS.index("let LANG")]
    for s in WINDOW_STRINGS:
        assert s in JS[JS.index("let LANG"):], s                                        # used
        assert re.search(r'^  ' + re.escape(json.dumps(s, ensure_ascii=False)) + r': \{ uk: "[^"]+", it: "[^"]+" \},$', body, re.M), s
        for lang in i18n.FILE_LANGS:
            assert i18n.catalog(lang).get(s), (lang, s)
    uk = " ".join(re.search(re.escape(json.dumps(s, ensure_ascii=False)) + r': \{ uk: "([^"]+)"', body).group(1)
                  for s in WINDOW_STRINGS)
    assert "«Так»" in uk and not re.search(r"\b(сам|зробив|зробила|встановив)\b", uk)


def test_lanterna_knows_how_it_updates_now():
    from lanterna import selfhelp
    about = selfhelp.about("en", version="1.1.11b17")
    assert "only the changed" in about and "offered as an update only to test versions" in about
    assert "becomes a helper by itself" in about and len(selfhelp.about("uk")) < 4000
