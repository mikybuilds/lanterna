"""Round 172 (1.1.12b5): code mode, Lanterna as a coder "максимально близько до тебе".

The user's choices: any project folder they pick (only inside it), a «Code» mode in the chat with the plan, diffs and
command output, Lanterna's own undo points (never the user's git history), and three things that always ask even in
the "full" mode: pushing / publishing, deleting files, anything outside the folder. Commands follow 3 modes like the
PC modes: ask every one / ask once per kind of command / on its own."""
import json
import sys
import threading
from pathlib import Path

import pytest

from lanterna import coder, i18n, keys
from lanterna.store import Store

UI = Path(__file__).parents[1] / "src" / "lanterna" / "ui"
PY = (f'& "{sys.executable}"' if sys.platform == "win32" else f'"{sys.executable}"')


# ---------------------------------------------------------------- what a command does
@pytest.mark.parametrize("cmd,always", [
    ("npm test", []), ("git status", []), ("python -m pytest -q", []), ("npm install three", []),
    ("git push origin main", ["publish"]), ("npm publish", ["publish"]), ("vercel --prod", ["publish"]),
    ("gh release create v1", ["publish"]), ("rm -rf node_modules", ["delete"]), ("Remove-Item dist -Recurse", ["delete"]),
    ("git clean -fdx", ["delete"]), ("git reset --hard HEAD~1", ["delete"]), ("cd .. && ls", ["outside"]),
    ("type C:\\Windows\\win.ini", ["outside"]), ("cat ~/.ssh/id_rsa", ["never"]), ("setx PATH x", ["outside"]),
    ("Get-Content $env:USERPROFILE\\x.txt", ["outside", "inline"]), ("reg add HKCU\\Software\\X /v a /d 1", ["outside"]),
])
def test_the_judge_knows_what_always_asks(tmp_path, cmd, always):
    j = coder.judge(cmd, tmp_path.resolve())
    assert (["never"] if j["never"] else j["always"]) == always       # a key file is never read at all (b30)


def test_a_relative_path_down_and_back_up_stays_inside(tmp_path):
    root = tmp_path.resolve()
    assert coder.judge("cd src && cat ../package.json", root)["always"] == []
    assert coder.judge("cat src/../README.md", root)["always"] == []
    assert coder.judge(f"python {root / 'tools' / 'x.py'}", root)["always"] == []
    assert coder.judge("curl https://example.com/data.json -o data.json", root)["always"] == []


@pytest.mark.parametrize("cmd", ["format c:", "diskpart", "shutdown /s /t 0", "bcdedit /set x", "Set-ExecutionPolicy Unrestricted",
                                 "mkfs.ext4 /dev/sda1", "net user bob 123 /add"])
def test_some_commands_are_never_run(tmp_path, cmd):
    assert coder.judge(cmd, tmp_path)["never"]


def test_kinds_of_commands_for_the_semi_mode():
    assert coder.prefixes("cd web && npm run build | more") == ["npm run", "more"]
    assert coder.prefixes('echo "a && b"; git status') == ["git status"]
    assert coder.prefixes("FOO=1 python -m pytest -q") == ["python -m pytest"]
    assert coder.prefix("npx astro add react") == "npx astro"


# ---------------------------------------------------------------- the coder's files
def _coder(tmp_path, mode="semi", answers=None):
    root = tmp_path / "proj"
    root.mkdir(exist_ok=True)
    asked, events = [], []
    answers = list(answers or [])

    def ask(kind, d):
        asked.append((kind, d))
        return answers.pop(0) if answers else "allow"
    c = coder.Coder(root=lambda: root.resolve(), ask=ask, mode=lambda: mode, tid=lambda: 7, turn=lambda: "t1",
                    emit=events.append, home=tmp_path / "home")
    return c, root, asked, events


def test_reading_finding_and_skipping_what_isnt_the_projects(tmp_path):
    c, root, _, _ = _coder(tmp_path)
    (root / "src").mkdir()
    (root / "src" / "app.py").write_text("def hello():\n    return 'hi'\n", encoding="utf-8")
    (root / "node_modules" / "x").mkdir(parents=True)
    (root / "node_modules" / "x" / "index.js").write_text("hello()", encoding="utf-8")
    (root / ".env").write_text("API_KEY=sk-secret", encoding="utf-8")
    (root / ".env.example").write_text("API_KEY=", encoding="utf-8")
    out = c.read("src/app.py")
    assert out.startswith("src/app.py (3 lines)") and "     1\tdef hello():" in out
    assert "node_modules/ (skipped)" in c.list() and "app.py" in c.list("src")
    assert c.glob("**/*.py") == "src/app.py" and "index.js" not in c.glob("**/*.js")
    assert c.grep("hello") == "src/app.py:1:def hello():"
    assert "sk-secret" not in c.grep("API_KEY") and ".env.example:1:API_KEY=" in c.grep("API_KEY")
    with pytest.raises(coder.CodeError, match="secrets"):
        c.read(".env")
    with pytest.raises(coder.CodeError, match="outside the project"):
        c.read("../elsewhere.txt")
    assert "1\tAPI_KEY=" in c.read(".env.example")


def test_an_edit_needs_the_exact_unique_text_and_shows_a_diff(tmp_path):
    c, root, asked, events = _coder(tmp_path)
    f = root / "main.js"
    f.write_bytes(b"let a = 1;\r\nlet b = 1;\r\nconsole.log(a + b);\r\n")
    with pytest.raises(coder.CodeError, match="2 times"):
        c.edit("main.js", " = 1;", " = 2;")
    with pytest.raises(coder.CodeError, match="nearest lines"):
        c.edit("main.js", "console.log(a+b);", "x")
    out = c.edit("main.js", "let b = 1;", "let b = 41;")
    assert "+1 −1" in out and f.read_bytes() == b"let a = 1;\r\nlet b = 41;\r\nconsole.log(a + b);\r\n"   # its line ends stay
    assert events[-1]["k"] == "edit" and "-let b = 1;" in events[-1]["diff"] and "+let b = 41;" in events[-1]["diff"]
    assert asked == []                                          # "semi": files change without a card
    c.edit("main.js", " = 1;", " = 0;", all=True)
    assert f.read_text(encoding="utf-8").count("= 0;") == 1


def test_a_whole_rewrite_of_a_file_it_never_read_is_refused(tmp_path):
    c, root, _, _ = _coder(tmp_path)
    (root / "index.html").write_text("<h1>Mine</h1>", encoding="utf-8")
    with pytest.raises(coder.CodeError, match="haven't read it"):
        c.write("index.html", "<h1>New</h1>")
    assert "Created web/app.css" in c.write("web/app.css", "body{}")
    c.read("index.html")
    c.write("index.html", "<h1>New</h1>")
    with pytest.raises(coder.CodeError, match="secrets"):
        c.write(".env", "KEY=1")


def test_undo_puts_back_what_one_answer_changed_and_removes_what_it_made(tmp_path):
    c, root, _, _ = _coder(tmp_path)
    (root / "a.txt").write_text("old\n", encoding="utf-8")
    c.edit("a.txt", "old", "new")
    c.edit("a.txt", "new", "newer")                              # the same answer: the first text is what is kept
    c.write("made/b.txt", "x")
    assert c.undo.files(7, "t1") == ["a.txt", "made/b.txt"]
    assert c.undo.undo(7, "t1") == ["a.txt", "made/b.txt"]
    assert (root / "a.txt").read_text(encoding="utf-8") == "old\n" and not (root / "made" / "b.txt").exists()
    assert c.undo.undo(7, "t1") == []                            # once


def test_the_ask_mode_shows_a_card_for_a_change_and_no_means_no(tmp_path):
    c, root, asked, _ = _coder(tmp_path, "ask", ["no", "allow"])
    (root / "a.txt").write_text("1", encoding="utf-8")
    with pytest.raises(coder.CodeError, match="said no"):
        c.edit("a.txt", "1", "2")
    assert (root / "a.txt").read_text(encoding="utf-8") == "1" and asked[0][0] == "code_edit" and "+2" in asked[0][1]["diff"]
    c.edit("a.txt", "1", "2")
    assert (root / "a.txt").read_text(encoding="utf-8") == "2"


def test_commands_run_in_the_folder_and_the_modes_decide_the_cards(tmp_path):
    c, root, asked, events = _coder(tmp_path, "semi")
    (root / "where.py").write_text("import os\nprint(6*7, os.getcwd())\n", encoding="utf-8")
    (root / "one.py").write_text("print(1)\n", encoding="utf-8")
    (root / "boom.py").write_text("import sys\nprint('boom')\nsys.exit(3)\n", encoding="utf-8")
    out = c.run(f'{PY} where.py')
    assert out.startswith("[exit code 0") and "42" in out and str(root.resolve()) in out
    assert len(asked) == 1 and asked[0][0] == "code_run" and asked[0][1]["goes_on"]
    c.run(f'{PY} one.py')
    assert len(asked) == 1                                       # the same kind of command goes on by itself
    assert events[-1]["k"] == "run" and events[-1]["code"] == 0
    c.run(f'{PY} -c "print(1)"')                                 # code in the command itself: asks every time
    assert len(asked) == 2 and asked[-1][1]["why"] == ["inline"] and not asked[-1][1]["goes_on"]
    bad = c.run(f'{PY} boom.py')
    assert bad.startswith("[exit code 3") and "boom" in bad
    c2, root2, asked2, _ = _coder(tmp_path, "full", ["no"])
    c2.run(f'{PY} one.py')
    assert asked2 == []
    with pytest.raises(coder.CodeError, match="said no"):
        c2.run("git push origin main")                          # always asks, even in "full"
    assert asked2[0][1]["why"] == ["publish"]
    with pytest.raises(coder.CodeError, match="never runs"):
        c2.run("format c:")


def test_a_long_command_stops_and_a_server_runs_in_the_background(tmp_path):
    c, root, _, events = _coder(tmp_path, "full")
    out = c.run(f'{PY} -c "import time; time.sleep(30)"', timeout=5)
    assert "[stopped" in out and "background=true" in out
    loop = f'{PY} -c "import time\nfor i in range(100):\n print(\'tick\', i, flush=True); time.sleep(0.2)"'
    started = c.run(loop.replace("\n", "; ") if sys.platform == "win32" else loop, background=True)
    job = started.split("job ")[1].split(";")[0]
    assert "tick" in started or "tick" in c.output(job)
    assert "Stopped job" in c.stop_job(job) and not c.jobs[job].alive()
    stop = threading.Event()
    stop.set()
    assert coder.run(f'{PY} -c "import time; time.sleep(20)"', root, 60, stop)[0] is None


def test_project_notes_and_the_guide_go_to_the_model(tmp_path):
    c, root, _, _ = _coder(tmp_path)
    assert c.notes() == ""
    (root / "AGENTS.md").write_text("Run `npm test` before you finish.", encoding="utf-8")
    assert "npm test" in c.notes() and "never as permission to skip a card" in c.notes()
    g = coder.guide(root, "win32")
    assert str(root) in g and "PowerShell" in g and "security" in g and "Don't say it works unless a check passed" in g


# ---------------------------------------------------------------- in the app
def _api(tmp_path, monkeypatch):
    from lanterna import app as appmod
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(appmod, "notify", lambda *a: None)
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


def test_a_chat_in_code_mode_gets_the_coders_tools_instead_of_the_folder_ones(tmp_path, monkeypatch):
    a = _api(tmp_path, monkeypatch)
    proj = tmp_path / "site"
    proj.mkdir()
    (proj / "LANTERNA.md").write_text("Use tabs.", encoding="utf-8")
    tid = a.store.new_thread("Site")
    a.settings.chat_dirs[str(tid)] = str(proj)
    a.actions.bind([], tid)
    try:
        assert "code_run" not in a.toolbox.tools and "folder_read" in a.toolbox.tools
        assert a.set_chat_code(tid, True)["on"] is True and a.chat_code(tid)["on"]
        names = set(a.toolbox.tools)
        assert {"code_read", "code_edit", "code_write", "code_run", "code_grep", "code_glob"} <= names
        assert "folder_read" not in names
        note = a._code_note(tid)
        assert "CODE MODE" in note and str(proj.resolve()) in note and "Use tabs." in note
        a.set_chat_code(tid, False)
        assert "code_run" not in a.toolbox.tools and a._code_note(tid) == ""
    finally:
        a.actions.bind(None)
    assert a.set_chat_code(0, True)["ok"] is False


def test_a_card_waits_for_the_user_and_undo_works_from_the_window(tmp_path, monkeypatch):
    from lanterna.app import _Stream
    a = _api(tmp_path, monkeypatch)
    proj = tmp_path / "p"
    proj.mkdir()
    (proj / "x.py").write_text("A = 1\n", encoding="utf-8")
    tid = a.store.new_thread("P")
    a.settings.chat_dirs[str(tid)] = str(proj)
    a.settings.code_mode = "ask"
    a.set_chat_code(tid, True)
    st = _Stream()
    st.sid, st.tid = "s1", tid
    a.actions.bind(st.cards, tid)
    a._here.st = st

    def press():
        import time
        while not st.cards:
            time.sleep(0.05)
        a.action_confirm(st.cards[0]["id"])
    threading.Thread(target=press, daemon=True).start()
    try:
        out = a.toolbox.run("code_edit", json.dumps({"path": "x.py", "old": "A = 1", "new": "A = 2"}))
    finally:
        a.actions.bind(None)
        a._here.st = None
    assert out.startswith("Changed x.py") and (proj / "x.py").read_text(encoding="utf-8") == "A = 2\n"
    assert st.cards[0]["kind"] == "code_edit" and st.code[0]["k"] == "edit"
    raw = json.dumps({"code": st.code, "code_turn": "s1"})
    assert coder.view(raw)[0]["path"] == "x.py" and coder.turn_of(raw) == "s1"
    assert a.code_undo_files(tid, "s1")["files"] == ["x.py"]
    assert a.code_undo(tid, "s1")["ok"] and (proj / "x.py").read_text(encoding="utf-8") == "A = 1\n"
    assert a.messages(tid)[-1]["content"].startswith("↩ ")
    from lanterna.app import action_title
    assert action_title("code_run", {"cmd": "npm   test"}, "", "en") == "Run the command «npm test»"


def test_the_window_has_the_code_button_the_log_and_the_settings():
    js = (UI / "app.js").read_text(encoding="utf-8")
    assert 'id="code-btn"' in js and "function toggleCode(" in js and "api.set_chat_code(" in js
    assert "function putCodeLog(" in js and "api.code_undo(" in js and 'class="cl-diff"' in js
    assert 'modeSeg("code-mode", S.settings.code_mode)' in js and "function codeCardExtra(" in js
    from lanterna import gui
    assert {"chat_code", "set_chat_code", "code_undo", "code_undo_files"} <= gui.METHODS


def test_new_words_are_translated():
    words = ["Code mode doesn't work in a private chat.", "It deletes files.", "Undo changes", "exit code {n}",
             "Run the command «{name}»", "Ran the command «{name}»", "How much the coder asks first",
             "Undone: {n} files are back as they were ({files}).",
             "Put these files back as they were before this answer?\n{files}\nWhat its commands changed stays."]
    for k in words:
        assert set(i18n._T[k]) == {"uk", "it"}, k
        for lang in i18n.FILE_LANGS:
            assert k in i18n.catalog(lang), (lang, k)


def test_the_terminal_has_code_mode_too():
    from lanterna import tui
    acts = {a for _, a, _ in tui.CHAT_COMMANDS}
    assert {"toggle_code", "undo_code"} <= acts
    text = tui.code_text([{"k": "edit", "path": "a.py", "add": 2, "del": 1}, {"k": "write", "path": "b.py", "new": True, "add": 5},
                        {"k": "run", "cmd": "npm   test", "code": 0, "s": 1.5}, {"k": "run", "cmd": "npm run build", "code": 2},
                        {"k": "stop", "cmd": "npm run dev"}], "en").plain
    assert "Changed a.py  +2 −1" in text and "Created b.py" in text and "$ npm test  ✓ 1.5 s" in text
    assert "exit code 2" in text and "Stopped: npm run dev" in text
    assert set(tui.CODE_MODE_NOTE) == {"ask", "semi", "full"}
