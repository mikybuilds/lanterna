"""Round 208 (1.1.12b46): a coder to trust with a real C++ project (the user's Windhawk mod, 13.12). code_check builds a
Windhawk mod exactly as Windhawk does (its compiler, its compile_flags.txt, @compilerOptions, @architecture, linked)
or syntax-checks other C/C++; code_outline maps a long file; C++ compilers are everyday commands; readable step
lines for the coder's tools; the side panel's refusal no longer resets the connection on Windows."""
import json
import shutil
from pathlib import Path

import pytest

from lanterna import coder, cppcheck
from lanterna.thinking import tool_step

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "lanterna"

MOD = """// ==WindhawkMod==
// @id              test-mod
// @name            Test mod
// @version         0.3
// @architecture    x86-64
// @compilerOptions -lole32 -fplugin=evil -Wl,--bad
// ==/WindhawkMod==

// ==WindhawkModReadme==
/*
# Test mod
static int not_code(int x) {
*/
// ==/WindhawkModReadme==

#include <windows.h>

struct Thing {
    int value;
    int Get() const {
        return value;
    }
};

static int Twice(int x) {
    return x * 2;
}

BOOL Wh_ModInit() {
    CoInitializeEx(nullptr, COINIT_APARTMENTTHREADED);
    return TRUE;
}

void Wh_ModUninit() {
    CoUninitialize();
}
"""


def _coder(tmp_path):
    events = []
    c = coder.Coder(root=lambda: tmp_path, ask=lambda k, d: "allow", mode=lambda: "semi", tid=lambda: 1,
                    turn=lambda: "t", emit=events.append, home=tmp_path / "_home")
    return c, events


# ---------------------------------------------------------------- the mod's header
def test_the_header_is_read():
    h = cppcheck.windhawk_header(MOD)
    assert h["id"] == "test-mod" and h["version"] == "0.3" and h["architecture"] == ["x86-64"]
    assert h["compilerOptions"] == ["-lole32", "-fplugin=evil", "-Wl,--bad"]
    assert cppcheck.windhawk_header("int main() {}") is None


def test_only_harmless_compiler_options_are_passed_on():
    ok = lambda o: bool(cppcheck._OPT_OK.match(o)) and "plugin" not in o.lower()   # noqa: E731
    for o in ("-lole32", "-ld2d1", "-DNAME=1", "-std=c++20", "-Wno-unused", "-O2", "-I../include"):
        assert ok(o), o
    for o in ("-fplugin=evil", "-fpass-plugin=x", "-Wl,--bad", "-Xclang", "-load", "-o", "out.dll", "@args.txt"):
        assert not ok(o), o


def test_windhawks_own_flags_are_used(tmp_path):
    (tmp_path / "Compiler").mkdir()
    (tmp_path / "Compiler" / "compile_flags.txt").write_text(
        "-x\nc++\n-std=c++23\n-target\nx86_64-w64-mingw32\n-DUNICODE\n-DWH_MOD\n-DWH_EDITING\n-include\nwindhawk_api.h\n",
        encoding="utf-8")
    assert cppcheck._flags(tmp_path) == ["-std=c++23", "-DUNICODE", "-DWH_MOD", "-include", "windhawk_api.h"]
    assert "-DWINVER=0x0A00" in cppcheck._flags(tmp_path / "none")        # no file: Windhawk's known defaults


def test_the_newest_engine_lib_is_found(tmp_path):
    for v in ("1.6.1", "1.7.3", "1.10.0"):
        (tmp_path / "Engine" / v / "64").mkdir(parents=True)
        (tmp_path / "Engine" / v / "64" / "windhawk.lib").write_bytes(b"x")
    assert cppcheck._engine_lib(tmp_path, "64").parent.name == "1.10.0"
    assert cppcheck._engine_lib(tmp_path, "arm64") is None


def test_compiler_messages_name_the_file_not_the_users_folder(tmp_path):
    msg = f"{tmp_path}\\mod.wh.cpp:12:3: error: expected ';'"
    assert cppcheck._short(msg, tmp_path) == "mod.wh.cpp:12:3: error: expected ';'"
    s = cppcheck._summary("a.cpp:1:2: error: x\na.cpp:3:4: warning: y\n1 error generated.", "a.cpp")
    assert s.startswith("1 error(s), 1 warning(s):")


# ---------------------------------------------------------------- building a real mod (on a PC with Windhawk)
HOME = cppcheck.windhawk_home()


@pytest.mark.skipif(HOME is None, reason="Windhawk isn't installed here")
def test_a_mod_builds_and_a_missing_library_is_caught(tmp_path):
    c, events = _coder(tmp_path)
    (tmp_path / "test.wh.cpp").write_text(MOD, encoding="utf-8")
    out = c.check("test.wh.cpp")
    assert "x86-64: builds without errors" in out and "x86:" not in out        # only its own architecture
    assert "Not passed on from @compilerOptions: -fplugin=evil -Wl,--bad" in out
    assert events[-1]["code"] == 0 and events[-1]["k"] == "run"
    (tmp_path / "test.wh.cpp").write_text(MOD.replace("-lole32 ", ""), encoding="utf-8")
    out = c.check("test.wh.cpp")
    assert "FAILED" in out and "CoInitializeEx" in out and str(tmp_path) not in out
    assert not list(tmp_path.glob("*.dll"))                                     # nothing written into the project


@pytest.mark.skipif(HOME is None, reason="Windhawk isn't installed here")
def test_a_syntax_error_comes_back_with_its_line(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / "test.wh.cpp").write_text(MOD.replace("return x * 2;", "return x * ;"), encoding="utf-8")
    out = c.check("")                                                            # every .wh.cpp in the project
    assert "test.wh.cpp:26:" in out and "error" in out and "Fix the first error first" in out


@pytest.mark.skipif(not cppcheck.working_compiler()[0], reason="no working C++ compiler here")
def test_a_plain_cpp_file_gets_a_syntax_check(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / "main.cpp").write_text("#include <vector>\nint main() { std::vector<int> v{1}; return v[0]; }\n",
                                       encoding="utf-8")
    assert "compiles without errors" in c.check("main.cpp")
    (tmp_path / "main.cpp").write_text("int main() { return nope; }\n", encoding="utf-8")
    assert "FAILED" in c.check("main.cpp")


def test_check_refuses_what_it_cant_check(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / "app.py").write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(coder.CodeError, match="code_run"):
        c.check("app.py")
    with pytest.raises(coder.CodeError, match="Give the file"):
        c.check("")


def test_a_mod_without_windhawk_says_so(tmp_path, monkeypatch):
    monkeypatch.setattr(cppcheck, "windhawk_home", lambda: None)
    c, _ = _coder(tmp_path)
    (tmp_path / "test.wh.cpp").write_text(MOD, encoding="utf-8")
    with pytest.raises(coder.CodeError, match="Windhawk isn't installed"):
        c.check("test.wh.cpp")


# ---------------------------------------------------------------- the outline of a long file
def test_the_outline_lists_definitions_not_comments_or_calls(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / "test.wh.cpp").write_text(MOD, encoding="utf-8")
    out = c.outline("test.wh.cpp")
    for want in ("1: // ==WindhawkMod==", "struct Thing {", "int Get() const {", "static int Twice(int x) {",
                 "BOOL Wh_ModInit() {", "void Wh_ModUninit() {", "// ==WindhawkModReadme=="):
        assert want in out, want
    assert "not_code" not in out and "CoInitializeEx" not in out and "return" not in out


@pytest.mark.parametrize("name,text,want,not_want", [
    ("a.py", "import os\n\nclass A:\n    def f(self):\n        return 1\n\nasync def g():\n    pass\n",
     ["3: class A:", "4: def f(self):", "7: async def g():"], ["import os"]),
    ("a.ts", "export function f() {}\nconst g = (x) => x\nlet y = 2\nclass C {}\n",
     ["1: export function f() {}", "2: const g = (x) => x", "4: class C {}"], ["let y"]),
    ("a.go", "package main\nfunc main() {}\ntype T struct{}\n", ["2: func main() {}", "3: type T struct{}"], ["package"]),
])
def test_the_outline_knows_other_languages(tmp_path, name, text, want, not_want):
    c, _ = _coder(tmp_path)
    (tmp_path / name).write_text(text, encoding="utf-8")
    out = c.outline(name)
    assert all(w in out for w in want) and not any(n in out for n in not_want), out


def test_the_outline_never_reads_a_secret_file(tmp_path):
    c, _ = _coder(tmp_path)
    (tmp_path / ".env").write_text("KEY=1\n", encoding="utf-8")
    with pytest.raises(coder.CodeError, match="secrets"):
        c.outline(".env")


# ---------------------------------------------------------------- commands and words
@pytest.mark.parametrize("cmd", ["clang++ -fsyntax-only a.cpp", "cl /c a.cpp", "clang-cl /c a.cpp",
                                 "x86_64-w64-mingw32-g++ a.cpp -o a.exe", "i686-w64-mingw32-clang++ a.cpp",
                                 '"C:/Program Files/Windhawk/Compiler/bin/clang++.exe" -fsyntax-only a.wh.cpp'])
def test_cpp_compilers_are_everyday_commands(cmd):
    assert coder.known(cmd) and "unknown" not in coder.judge(cmd, "C:/p")["always"]


def test_a_mingw_name_isnt_a_way_around_the_list():
    assert not coder.known("x86_64-w64-mingw32-evil a.cpp")


def test_the_guide_and_the_self_check_know_cpp():
    g = coder.guide(Path("C:/p"))
    assert "code_check" in g and "code_outline" in g and "Wh_ModUninit" in g and "-lole32" in g
    from lanterna import chat
    assert "C/C++: code_check" in chat.REVIEW_NOTE


def test_the_coders_steps_read_as_words():
    assert tool_step("code_run", json.dumps({"command": "npm test"}), "uk") == "Запускаю: npm test"
    assert tool_step("code_check", "{}", "uk") == "Перевіряю, чи компілюється"
    assert tool_step("chat_qr", "{}", "it") == "Creo un codice QR"
    for name in ("code_list", "code_glob", "code_grep", "code_read", "code_outline", "code_edit", "code_write",
                 "code_run", "code_check", "code_screenshot", "code_share", "code_output", "code_stop", "chat_show"):
        assert "code_" not in tool_step(name, "{}", "uk") and "chat_" not in tool_step(name, "{}", "uk"), name


# ---------------------------------------------------------------- the side panel's refusal
def test_a_refused_side_panel_call_reads_the_body_first():
    src = (SRC / "browser.py").read_text(encoding="utf-8")
    body = src[src.index("    def do_POST(self):"):src.index("    def _websocket(self)")]
    assert body.index("self.rfile.read(n)") < body.index("return self._send(403")


# ---------------------------------------------------------------- the phone sees what an answer showed
def _phone(tmp_path, items):
    from types import SimpleNamespace

    from lanterna import phoneapp
    msgs = [{"role": "user", "content": "make it", "at": 1.0},
            {"role": "assistant", "content": "done", "at": 2.5, "sources": {"shown": items}}]
    api = SimpleNamespace(messages=lambda tid: msgs, settings=SimpleNamespace(lang="uk"))
    app = phoneapp.PhoneApp.__new__(phoneapp.PhoneApp)
    app.api = api
    return app, msgs


def test_the_phone_gets_names_not_paths(tmp_path):
    from lanterna import phoneapp
    files = phoneapp._files({"sources": {"shown": [
        {"path": str(tmp_path / "shot.png"), "label": "shot.png", "image": True, "caption": "390×844"},
        {"path": str(tmp_path / "index.html"), "label": "site/index.html", "image": False}]}})
    assert files == [{"n": 0, "name": "shot.png", "image": True, "caption": "390×844"},
                     {"n": 1, "name": "site/index.html", "image": False}]
    assert str(tmp_path) not in json.dumps(files)


def test_the_phone_gets_a_shown_file_by_the_answer_and_its_number(tmp_path):
    (tmp_path / "shot.png").write_bytes(b"\x89PNG data")
    (tmp_path / "big.bin").write_bytes(b"x")
    app, _ = _phone(tmp_path, [{"path": str(tmp_path / "shot.png"), "label": "shot.png", "image": True},
                               {"path": str(tmp_path / "gone.txt"), "label": "gone.txt", "image": False}])
    r = app._shown(5, {"at": 2.5, "n": 0})
    assert r["image"] and r["name"] == "shot.png" and r["data"].startswith("data:image/png;base64,")
    assert app._shown(5, {"at": 2.5, "n": 1}) == {"error": "gone"}
    assert app._shown(5, {"at": 1.0, "n": 0}) == {"error": "gone"}          # a user message has nothing
    assert app._shown(5, {"at": 2.5, "n": 7}) == {"error": "gone"}
    assert app._shown(5, {"at": "x", "n": 0}) == {"error": "gone"}


def test_the_phone_never_gets_a_secret_or_a_huge_file(tmp_path, monkeypatch):
    from lanterna import phoneapp
    (tmp_path / ".env").write_text("KEY=1", encoding="utf-8")
    (tmp_path / "big.zip").write_bytes(b"x" * 20)
    monkeypatch.setattr(phoneapp, "SHOWN_MAX", 10)
    app, _ = _phone(tmp_path, [{"path": str(tmp_path / ".env"), "label": ".env"},
                               {"path": str(tmp_path / "big.zip"), "label": "big.zip"}])
    assert app._shown(5, {"at": 2.5, "n": 0}) == {"error": "gone"}
    assert app._shown(5, {"at": 2.5, "n": 1}) == {"error": "big"}


def test_the_phone_page_draws_and_asks_for_them():
    js = (SRC / "phone_app" / "app.js").read_text(encoding="utf-8")
    assert "function shownHtml(files, at)" in js and 'call("shown", { tid: current.tid' in js
    from lanterna import phoneapp
    assert "shown" in phoneapp.CALLS and "This file is no longer on the computer." in phoneapp.STRINGS


# ---------------------------------------------------------------- the sixteenth audit's findings
@pytest.mark.parametrize("line,pw", [
    ('"Db": "Server=db;User Id=sa;Password=MySecret(1);"', "MySecret(1)"),
    ("    command: redis-server --requirepass Abc(def) --port 6379", "Abc(def)"),
    ('"Db": "Server=db;Password=Summer(2024)!;"', "Summer(2024)!"),
    ('"Db": "Server=db;Password=(Hunter2);"', "(Hunter2)"),
    ("    command: redis-server --requirepass $(Hunter2x)", "$(Hunter2x)"),
])
def test_p1_passwords_that_look_like_calls_are_hidden(tmp_path, line, pw):
    name = "compose.yaml" if "redis" in line else "appsettings.json"
    (tmp_path / name).write_text(line + "\n", encoding="utf-8")
    coder.key_files.__defaults__[-1].clear()
    assert pw not in coder.hide_secrets(line, tmp_path.resolve(), {})


@pytest.mark.parametrize("v", ["get_secret(DB_NAME)", "decrypt(ENCRYPTED_DB_PW)", "base64.b64decode(ENC_PW).decode()",
                               "read_secret(path)", "$(cat", "(none)", "getpass()"])
def test_p1_code_is_still_code(v):
    assert coder._code_value(v)


@pytest.mark.parametrize("cmd", ["git push origin --delete main", "git push origin :main", "git push --mirror",
                                 "git push --prune origin", "git push --all origin", "git push origin main --tags"])
def test_p2_one_yes_to_a_push_never_covers_deletes_or_mirrors(cmd):
    assert coder.push_key(cmd) == "" and coder.push_key("git push origin main") == "push:origin"


@pytest.mark.parametrize("cmd", ["git push origin --delete main", "git push origin :old", "git push --mirror"])
def test_p2_a_remote_delete_is_a_delete(cmd):
    assert "delete" in coder.judge(cmd, Path("C:/p"))["always"]


@pytest.mark.parametrize("text", ["Хочеш, зараз зроблю ще темну тему?", "Якщо хочеш — зараз перепишу меню під телефон.",
                                  "Скажи, якщо потрібні зміни, і я зараз зроблю.", "Se vuoi, mi metto subito al lavoro.",
                                  "Want a dark theme too? Say yes and I'll start working on it right away.",
                                  "Stay tuned for the next release notes."])
def test_p3_an_offer_is_not_a_promise(text):
    from lanterna.chat import promise_phrase
    assert promise_phrase(text) == ""


@pytest.mark.parametrize("text", ["Дай мені трохи часу, повертаюся з результатом!", "Зараз все перероблю.",
                                  "Напиши **«продовжуй»**, і я зроблю решту."])
def test_p3_a_promise_is_still_a_promise(text):
    from lanterna.chat import promise_phrase
    assert promise_phrase(text)


def test_p4_a_check_that_breaks_off_keeps_the_written_answer():
    src = (SRC / "chat.py").read_text(encoding="utf-8")
    body = src[src.index("    def _extra_pass("):src.index("    def _reply(")]
    assert "except ProviderError" in body and "return reply +" in body and "return new if new.strip() else reply" in body
    ask = src[src.index("    def ask(self, text"):src.index("        claim = self._claim(reply, w)")]
    assert ask.count("yield from self._extra_pass(") == 3          # promise, the code nudge (round 210), review


def test_p5_a_shown_script_is_never_run_by_a_click(tmp_path, monkeypatch):
    from lanterna import app as appmod, pcfiles
    for ext in (".bat", ".cmd", ".js", ".vbs", ".hta", ".exe", ".py", ".ps1", ".cpp"):
        assert ext not in appmod.VIEW_EXT
    for ext in (".bat", ".cmd", ".js", ".vbs", ".hta", ".exe", ".ps1"):
        assert ext in appmod.RUNS_EXT
    shown, ran = [], []
    monkeypatch.setattr(pcfiles, "_open_in_file_manager", lambda p: shown.append(p))
    import os
    monkeypatch.setattr(os, "startfile", lambda p: ran.append(p), raising=False)
    api = appmod.Api.__new__(appmod.Api)
    f = tmp_path / "run.bat"
    f.write_text("echo hi", encoding="utf-8")
    api._shown = lambda path: Path(path)
    assert api.open_shown(str(f)) and shown == [f] and ran == []


def test_p6_p10_drafts():
    js = (SRC / "ui" / "app.js").read_text(encoding="utf-8")
    assert 'privateNext ? "-new" : "new"' in js and 'delete drafts["-new"]' in js
    send = js[js.index("const newKey = thread ?"):]
    assert "if (newKey) delete drafts[newKey];" in send[:3000] and "delete drafts.new" not in js


def test_p7_no_check_pass_after_the_user_said_no():
    src = (SRC / "chat.py").read_text(encoding="utf-8")
    body = src[src.index("    def _wants_review("):src.index("    def _fill_empty(")]
    assert '"said no" in str(e)' in body and "self._ran(w)" in body


def test_p8_hashes_under_a_key_header_stay_visible(tmp_path):
    dash = "-" * 5
    text = ('HEAD = "' + dash + "BEGIN PRIVATE " + "KEY" + dash + '"\n'
            'SHA1 = "' + "a3f5" * 16 + '"\n'
            'SHA2 = "' + "9bc1" * 16 + '"\n')
    assert coder.hide_secrets(text, tmp_path, {}) == text


def test_p9_private_chats_keep_their_pictures(tmp_path):
    from lanterna.store import Store
    s = Store(tmp_path / "db.sqlite")
    tid = s.new_private() if hasattr(s, "new_private") else None
    if tid is None:
        pytest.skip("no private chats in this store")
    s.add(tid, "assistant", "done", "", "", json.dumps({"shown": [{"path": "C:/x/shot.png"}]}))
    assert s.shown_somewhere("C:/x/shot.png") and not s.shown_somewhere("C:/x/other.png")


def test_p11_old_screenshots_are_cleaned(tmp_path, monkeypatch):
    import os
    import time as _t
    monkeypatch.setattr(coder, "SHOTS_MAX", 3)
    for i in range(5):
        f = tmp_path / f"shot-{i}.png"
        f.write_bytes(b"x")
        os.utime(f, (_t.time() - i * 60, _t.time() - i * 60))
    old = tmp_path / "old.png"
    old.write_bytes(b"x")
    os.utime(old, (_t.time() - 40 * 86400,) * 2)
    coder.prune_shots(tmp_path)
    assert sorted(f.name for f in tmp_path.iterdir()) == ["shot-0.png", "shot-1.png", "shot-2.png"]


def test_p12_only_the_newest_answers_keep_their_tool_lists():
    from lanterna import chat
    hist = [{"role": "assistant", "content": f"a{i}", "acts": [f"code_write f{i}.txt"]} for i in range(7)]
    out = chat.recent_acts(hist)
    assert all("acts" not in m for m in out)
    assert [("f%d.txt" % i) in m["content"] for i, m in enumerate(out)] == [False, False, False, True, True, True, True]


def test_p13_a_post_body_has_a_time_limit():
    src = (SRC / "browser.py").read_text(encoding="utf-8")
    body = src[src.index("    def do_POST(self):"):src.index("    def _websocket(self)")]
    assert "self.connection.settimeout(POST_TIMEOUT)" in body and "except OSError" in body


def test_p14_the_file_name_comes_first():
    js = (SRC / "ui" / "app.js").read_text(encoding="utf-8")
    assert '<span class="sf-name">' in js and "${shownName(f.label)}" in js


def test_cloudflare_gets_an_empty_string_not_null():
    """A real check (13.12): Workers AI refused a tool round whose answer had no words ("content": null)."""
    src = (SRC / "providers.py").read_text(encoding="utf-8")
    body = src[src.index("    def _stream(self, model"):]
    body = body[:body.index("        body = {")]
    assert 'self.provider.id == "cloudflare"' in body and '{**m, "content": ""}' in body


def test_code_work_that_broke_off_stays_in_the_chat_with_its_changes():
    """A real check on a Windhawk mod (13.12): the limits ran out after five changes; the files were changed, but the
    chat had nothing: no changes to look at, no Undo, nothing for the next answer to know."""
    import threading
    from types import SimpleNamespace

    from lanterna import app as appmod
    saved = []
    api = appmod.Api.__new__(appmod.Api)
    api.settings = SimpleNamespace(lang="uk")
    api.store = SimpleNamespace(add=lambda *a: saved.append(a))
    st = SimpleNamespace(lock=threading.Lock(), error={"kind": "rate", "retry_at": "12:03"},
                         code=[{"k": "edit", "path": "mod.wh.cpp", "add": 3, "del": 0}],
                         used=[("code_read", '{"path": "mod.wh.cpp"}'), ("code_edit", '{"path": "mod.wh.cpp"}')])
    api._keep_broken_work(st, 7, "s1", "rate")
    tid, role, text, _, _, src = saved[0]
    data = json.loads(src)
    assert tid == 7 and role == "assistant" and "Відкотити зміни" in text and "12:03" in text
    assert data["code_turn"] == "s1" and data["code"][0]["path"] == "mod.wh.cpp"
    assert data["acts"] == ["code_read(mod.wh.cpp)", "code_edit(mod.wh.cpp)"] and st.error["saved"]
    saved.clear()
    st.code = [{"k": "run", "cmd": "npm test"}]                 # nothing changed: only the error, as before
    api._keep_broken_work(st, 7, "s2", "rate")
    assert saved == []


def test_a_broken_compiler_is_not_taken_for_an_error_in_the_code(tmp_path, monkeypatch):
    """Windows CI (13.12): its clang++ couldn't build even <vector>; that said nothing about the user's code."""
    monkeypatch.setattr(cppcheck, "find_compilers", lambda: ["C:/LLVM/bin/clang++.exe", "C:/mingw64/bin/g++.exe"])
    runs = []

    def run(argv, cwd):
        runs.append(argv)
        if "clang" in argv[0]:
            return 1, f"{cwd}/probe.cpp:1:10: fatal error: 'vector' file not found", 0.1
        return 0, "", 0.1
    monkeypatch.setattr(cppcheck, "_run", run)
    monkeypatch.setattr(cppcheck, "_WORKS", {})
    assert cppcheck.working_compiler() == ("C:/mingw64/bin/g++.exe",
                                           ["clang++: probe.cpp:1:10: fatal error: 'vector' file not found"])
    (tmp_path / "main.cpp").write_text("int main() {}\n", encoding="utf-8")
    ok, report, _ = cppcheck.check_plain(tmp_path / "main.cpp", tmp_path)
    assert ok and "with g++" in report and runs[-1][0].endswith("g++.exe")
    monkeypatch.setattr(cppcheck, "find_compilers", lambda: ["C:/LLVM/bin/clang++.exe"])
    with pytest.raises(cppcheck.CheckError, match="can't build even a small standard program"):
        cppcheck.check_plain(tmp_path / "main.cpp", tmp_path)
