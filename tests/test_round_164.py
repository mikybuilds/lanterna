"""Round 164 (1.1.11b16): your own helpers, roles you write yourself (like GPTs or Gems).

A helper has a name, an icon from Lanterna's own set, instructions (up to 1500 characters) and up to 3 example
questions. It is picked like a role: the Role menu under the message box (built-in roles, then «My helpers», then
«New helper…»), F6 in the terminal (a list now), `lanterna ask --role <its name>`. A new chat with a helper shows its
example questions as buttons; a press puts the question in the box. Helpers are made, changed and deleted there or in
Settings → Chats. They live in the chat database, so the encrypted sync and the backup carry them, and so does each
chat's role now (it moved from the settings into the chat): the newest change wins, a deleted helper never comes back
and its chats go on without a role.
"""
import asyncio
import io
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

import httpx
import pytest

from lanterna import backup, cli, gui, i18n, keys, roles, sync
from lanterna.config import Settings
from lanterna.discovery import Candidate
from lanterna.providers import PROVIDERS, Client
from lanterna.router import Router
from lanterna.store import Store

ROOT = Path(__file__).parents[1]
SRC = ROOT / "src" / "lanterna"
JS = (SRC / "ui" / "app.js").read_text(encoding="utf-8")
CHEF = {"name": "Кухар", "icon": "heart", "text": "Ти кухар. Пропонуй прості рецепти з того, що є вдома.",
        "examples": ["Що приготувати з яєць?", "Швидкий сніданок"]}


def _api(tmp_path, monkeypatch, reply="ok"):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    api = Api(store=Store(tmp_path / "t.db"), scheduler=False)
    api.settings.follow_ups = api.settings.ai_titles = api.settings.auto_memory = False
    bodies = []

    def h(req):
        bodies.append(json.loads(req.content))
        return httpx.Response(200, content=('data: {"choices": [{"delta": {"content": "%s"}}]}\n\ndata: [DONE]\n\n' % reply).encode())
    router = Router([Candidate("groq", "g1", 90)], client_for=lambda pid: Client(PROVIDERS[pid], "k", transport=httpx.MockTransport(h)))
    monkeypatch.setattr(api, "_get_router", lambda refresh=False: router)
    return api, bodies


def _ask(api, tid, text):
    sid = api.send(tid, text)["stream"]
    for _ in range(200):
        if api.poll(sid)["done"]:
            return
        time.sleep(0.03)


def _save(store, data=CHEF, uid=""):
    return store.save_helper(uid, **roles.clean_helper(data))


# ---------------------------------------------------------------- what a helper is
def test_a_helper_is_kept_tidy():
    h = roles.clean_helper({"name": "  Мій\n  кухар  " + "x" * 60, "icon": "rocket", "text": "  Ти кухар.\r\n" + "y" * 3000,
                            "examples": ["  Що\nприготувати?  ", "", "  ", "z" * 300, "четверте", "п'яте"]})
    assert h["name"] == ("Мій кухар " + "x" * 60)[:roles.NAME_LIMIT] and len(h["name"]) == 40
    assert h["icon"] == "role"                                            # not one of Lanterna's own: the first one
    assert h["text"].startswith("Ти кухар.\n") and len(h["text"]) == roles.INSTRUCTIONS_LIMIT == 1500
    assert h["examples"] == ["Що приготувати?", "z" * roles.EXAMPLE_LIMIT, "четверте"]     # 3, one line each
    assert roles.clean_helper({"examples": "Перше\nДруге"})["examples"] == ["Перше", "Друге"]
    assert roles.clean_helper(None) == {"name": "", "icon": "role", "text": "", "examples": []}
    assert roles.clean_role("tutor") == "tutor" and roles.clean_role("abc") == "" and roles.clean_role("abc", {"abc"}) == "abc"
    assert len(roles.ICONS) == 20 and roles.MAX_HELPERS == 30


def test_a_role_or_a_helper_by_its_name():
    mine = [{"id": "h1", "name": "Кухар"}, {"id": "h2", "name": "English teacher"}]
    assert roles.find("translator", mine) == "translator"
    assert roles.find("  Proofreader ", mine) == "proofreader"
    assert roles.find("перекладач", mine, "uk") == "translator"           # in the app's language too
    assert roles.find("КУХАР", mine) == "h1" and roles.find("english   teacher", mine) == "h2"
    assert roles.find("h2", mine) == "h2"
    assert roles.find("pirate", mine) == "" and roles.find("", mine) == ""


def test_the_model_is_told_who_it_is():
    note = roles.system_note("Відповідай коротко.", {"name": "Кухар", "text": "Ти кухар."}, "uk")
    assert note.startswith("In this chat you are «Кухар», a helper the user made for themselves.")
    assert "Follow the user's instructions for this helper (unless safety says otherwise):\nТи кухар." in note
    assert note.endswith("Відповідай коротко.") and "every chat" in note
    assert roles.system_note("", {"name": "Кухар", "text": "  "}).endswith("Act as its name says.")
    assert "tutor" in roles.system_note("", "tutor")                        # the built-in ones as before


# ---------------------------------------------------------------- kept in the chat database
def test_the_database_keeps_helpers_and_each_chats_role(tmp_path):
    st = Store(tmp_path / "t.db")
    a = _save(st)
    b = _save(st, {"name": "Тренер", "icon": "star", "text": "", "examples": []})
    assert [h["name"] for h in st.helpers()] == ["Кухар", "Тренер"]       # in the order they were made
    assert st.helper(a) == {"id": a, "name": "Кухар", "icon": "heart", "text": CHEF["text"], "examples": CHEF["examples"]}
    assert _save(st, {**CHEF, "name": "Шеф"}, a) == a and st.helper(a)["name"] == "Шеф"
    assert st.helper("") is None and st.helper("nope") is None
    tid, other = st.new_thread("Вечеря"), st.new_thread("Інше")
    st.set_role(tid, a)
    st.set_role(other, "tutor")
    assert st.role(tid) == a and st.role(other) == "tutor"
    assert st.delete_helper(a) is True and st.delete_helper(a) is False
    assert st.role(tid) == "" and st.role(other) == "tutor"               # its chat goes on without a role
    assert [h["id"] for h in st.helpers()] == [b]
    # a private chat keeps its role in memory only
    p = st.new_private()
    st.set_role(p, b)
    assert st.role(p) == b
    st.delete_helper(b)
    assert st.role(p) == "" and "helpers" not in st.export_sync()
    st.close()


def test_the_app_checks_what_it_saves(tmp_path, monkeypatch):
    api, _ = _api(tmp_path, monkeypatch)
    assert api.save_helper({"name": "   ", "text": "x"}) == {"ok": False, "error": "name"}
    r = api.save_helper(CHEF)
    assert r["ok"] and r["helper"]["name"] == "Кухар" and r["items"] == [r["helper"]]
    hid = r["helper"]["id"]
    assert api.save_helper({**CHEF, "name": "кухар"}) == {"ok": False, "error": "same"}       # any case
    assert api.save_helper({**CHEF, "id": hid, "text": "Ти шеф."})["helper"]["text"] == "Ти шеф."   # itself: fine
    tid = api.new_thread()["id"]
    assert api.set_chat_role(tid, hid) == {"ok": True, "role": hid}
    assert api.chat_role(tid) == {"role": hid, "name": "Кухар", "icon": "heart", "examples": CHEF["examples"]}
    assert api.set_chat_role(tid, "made-up") == {"ok": True, "role": ""}
    api.set_chat_role(tid, hid)
    assert api.delete_helper(hid) == {"ok": True, "items": []}
    assert api.chat_role(tid) == {"role": ""} and api.delete_helper(hid)["ok"] is False
    for i in range(roles.MAX_HELPERS):
        assert api.save_helper({"name": f"Помічник {i}"})["ok"]
    assert api.save_helper({"name": "Ще один"}) == {"ok": False, "error": "many", "max": 30}
    first = api.helpers()[0]
    assert api.save_helper({**first, "text": "Змінено"})["ok"]                 # a change is not one more


def test_the_model_gets_the_helper(tmp_path, monkeypatch):
    api, bodies = _api(tmp_path, monkeypatch)
    api.save_settings({"instructions": "Відповідай коротко."})
    hid = api.save_helper(CHEF)["helper"]["id"]
    a, b = api.new_thread()["id"], api.new_thread()["id"]
    api.set_chat_role(a, hid)
    _ask(api, a, "Що на вечерю?")
    system = bodies[-1]["messages"][0]["content"]
    assert "In this chat you are «Кухар»" in system and CHEF["text"] in system and "Відповідай коротко." in system
    _ask(api, b, "Привіт")
    assert "Кухар" not in bodies[-1]["messages"][0]["content"]
    api.delete_helper(hid)                                                     # deleted: the chat has no role now
    _ask(api, a, "А на сніданок?")
    assert "Кухар" not in bodies[-1]["messages"][0]["content"]
    p = api.new_thread(private=True)["id"]
    hid = api.save_helper(CHEF)["helper"]["id"]
    api.store.set_role(p, hid)
    _ask(api, p, "Що приготувати?")
    system = bodies[-1]["messages"][0]["content"]
    assert "In this chat you are «Кухар»" in system and "private chat" in system


def test_old_roles_move_from_the_settings_into_the_chats(tmp_path, monkeypatch):
    from lanterna.app import Api
    api, _ = _api(tmp_path, monkeypatch)
    a, b = api.new_thread()["id"], api.new_thread()["id"]
    api.store.set_role(b, "tutor")
    api.settings.chat_roles = {str(a): "translator", str(b): "proofreader", "999": "tutor", "x": "tutor", "-3": "tutor"}
    api.settings.save()
    again = Api(store=api.store, scheduler=False)
    assert again.chat_role(a) == {"role": "translator"}
    assert again.chat_role(b) == {"role": "tutor"}                          # what the chat has already stays
    assert again.settings.chat_roles == {} and Settings.load().chat_roles == {}


# ---------------------------------------------------------------- to the other computer, and back from a backup
def test_helpers_and_roles_go_to_the_other_computer(tmp_path):
    here, there = Store(tmp_path / "here.db"), Store(tmp_path / "there.db")
    hid = _save(here)
    tid = here.new_thread("Вечеря")
    here.set_role(tid, hid)
    merged = sync.merge(there.export_sync(), here.export_sync())
    there.import_sync(merged)
    tid2 = there.threads()[0]["id"]
    assert there.helpers() == here.helpers() and there.role(tid2) == hid
    time.sleep(0.01)
    _save(there, {**CHEF, "name": "Шеф-кухар", "examples": []}, hid)            # changed there later: it wins
    time.sleep(0.01)
    here.set_role(tid, "tutor")                                                 # …and the role here later: it wins
    merged = sync.merge(here.export_sync(), there.export_sync())
    assert sync.merge(there.export_sync(), here.export_sync()) == merged        # the order doesn't matter
    here.import_sync(merged)
    there.import_sync(merged)
    assert here.helper(hid)["name"] == "Шеф-кухар" == there.helper(hid)["name"] and here.helper(hid)["examples"] == []
    assert here.role(tid) == "tutor" == there.role(tid2)
    # deleted there: gone here too, its chats go on without a role, and an old copy doesn't bring it back
    time.sleep(0.01)
    here.set_role(tid, hid)
    there.import_sync(sync.merge(there.export_sync(), here.export_sync()))
    old = here.export_sync()
    time.sleep(0.01)
    there.delete_helper(hid)
    assert there.role(tid2) == ""
    here.import_sync(sync.merge(old, there.export_sync()))
    assert here.helpers() == [] and here.role(tid) == ""
    there.import_sync(sync.merge(there.export_sync(), old))
    assert there.helpers() == [] and there.role(tid2) == ""
    here.close()
    there.close()


def test_without_helpers_the_copy_stays_as_it_was(tmp_path):
    st = Store(tmp_path / "t.db")
    st.new_thread("Чат")
    snap = st.export_sync()
    assert "helpers" not in snap and "role" not in next(iter(snap["threads"].values()))
    assert "helpers" not in sync.merge(snap, sync.empty())                     # an older Lanterna's copy: no ping-pong
    _save(st)
    assert set(sync.merge(sync.empty(), st.export_sync())["helpers"]) == {st.helpers()[0]["id"]}
    st.close()


def test_a_backup_brings_helpers_and_roles_back(tmp_path):
    st = Store(tmp_path / "t.db")
    hid = _save(st)
    tid, tut = st.new_thread("Вечеря"), st.new_thread("Уроки")
    st.add(tid, "user", "Що приготувати?")
    st.set_role(tid, hid)
    st.set_role(tut, "tutor")
    data = backup.snapshot(st)["data"]
    assert data["helpers"][hid]["name"] == "Кухар"
    fresh = Store(tmp_path / "fresh.db")
    assert fresh.restore(data) == {"chats": 2, "messages": 1, "facts": 0, "reminders": 0, "tasks": 0, "helpers": 1}
    roles_back = {t["title"]: fresh.role(t["id"]) for t in fresh.threads()}
    assert roles_back == {"Вечеря": hid, "Уроки": "tutor"} and fresh.helpers()[0]["name"] == "Кухар"
    assert fresh.restore(data)["helpers"] == 0                                 # twice: nothing more
    # a helper of the same name that is here already stands for the one in the backup
    other = Store(tmp_path / "other.db")
    mine = _save(other, {"name": "кухар", "icon": "star"})
    assert other.restore(data)["helpers"] == 0
    assert [h["id"] for h in other.helpers()] == [mine]
    assert {other.role(t["id"]) for t in other.threads()} == {mine, "tutor"}
    # deleted here, then the backup restored: it comes back (on purpose), under an id sync doesn't delete again
    st.delete_helper(hid)
    assert st.restore(data)["helpers"] == 1 and st.helpers()[0]["name"] == "Кухар" and st.helpers()[0]["id"] != hid
    for s in (st, fresh, other):
        s.close()


# ---------------------------------------------------------------- lanterna ask --role <a helper's name>
class _Tty(io.StringIO):
    def isatty(self):
        return True


def _cli(monkeypatch, tmp_path):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    bodies = []

    def h(req):
        bodies.append(json.loads(req.content))
        return httpx.Response(200, content=b'data: {"choices": [{"delta": {"content": "Omelette"}}]}\n\ndata: [DONE]\n\n')
    monkeypatch.setattr(cli, "get_models", lambda *a, **k: [Candidate("groq", "g1", 90)])
    real = Router
    monkeypatch.setattr(cli, "Router", lambda cands: real(cands, sleep=lambda s: None, client_for=lambda pid: Client(
        PROVIDERS[pid], "k", transport=httpx.MockTransport(h))))
    return bodies


def _run(question, **kw):
    out, err = io.StringIO(), io.StringIO()
    s = Settings()
    s.lang = "en"
    code = cli.ask_cmd(s, question, stdin=_Tty(), out=out, err=err, lookups=False, **kw)
    return code, out.getvalue(), err.getvalue()


def test_lanterna_ask_with_a_helper(monkeypatch, tmp_path):
    bodies = _cli(monkeypatch, tmp_path)
    st = Store()
    hid = _save(st)
    st.close()
    code, out, err = _run("what's for dinner?", role="кухар", save=True)
    assert (code, out, err) == (0, "Omelette\n", "")
    assert "In this chat you are «Кухар»" in bodies[-1]["messages"][0]["content"]
    st = Store()
    tid = st.threads()[0]["id"]
    assert st.role(tid) == hid                                                 # the saved chat goes on with it
    st.close()
    code, out, err = _run("hi", role="pirate")
    assert code == 2 and out == "" and len(bodies) == 1
    assert err.strip() == "There is no role or helper called «pirate». You have: Tutor, Translator, Proofreader, Кухар."
    assert _run("hi", role="Translator")[0] == 0 and "translat" in bodies[-1]["messages"][0]["content"].lower()
    assert 'or as one of your own "\n                    "helpers (its name)"' in (SRC / "cli.py").read_text(encoding="utf-8")   # --help


# ---------------------------------------------------------------- the window and the terminal
def test_the_window_and_the_terminal_know_the_helpers():
    from lanterna import tui
    assert {"helpers", "save_helper", "delete_helper"} <= gui.METHODS
    demo = (ROOT / "tools" / "ui_demo.py").read_text(encoding="utf-8")
    real = demo[demo.index("REAL = {"):demo.index("}", demo.index("REAL = {"))]
    assert all(f'"{m}"' in real for m in ("helpers", "save_helper", "delete_helper"))
    pairs = re.findall(r'\["(\w+)", "([^"]+)"\]', JS[JS.index("const HELPER_ICONS = "):JS.index("let HELPERS = []")])
    assert [k for k, _ in pairs] == list(roles.ICONS) == list(tui.ICON_NAMES)  # the same icons, in the same order
    assert dict(pairs) == tui.ICON_NAMES
    sprite = (SRC / "ui" / "index.html").read_text(encoding="utf-8")
    assert all(f'<symbol id="i-{k}"' in sprite for k in roles.ICONS), [k for k in roles.ICONS if f'id="i-{k}"' not in sprite]
    assert f'const HELPER_HINT = "{tui.HELPER_HINT}";' in JS
    for k, v in tui.HELPER_ERRS.items():
        assert f'{k}: "{v}"' in JS
    for s in ("api.helpers()", "api.save_helper(", "api.delete_helper(", 'role="radiogroup"', 'id="hp-err" role="alert"',
              "function helperStart(x)", "function paintHelpers(box)", "function helperDialog(x, after)", 'data-a="+new"'):
        assert s in JS, s
    assert hasattr(tui._ChatScreen, "action_next_role") and hasattr(tui, "HelperScreen")


def test_what_a_helper_does_in_one_line(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("node is not installed")
    part = JS[JS.index("function helperWords(x)"):JS.index("let newChatRole")]
    run = tmp_path / "w.js"
    texts = ["Ти кухар. Пропонуй прості рецепти з того, що є вдома.", "", "Коротко.", "a " * 100,
             "Ти вчитель англійської, який говорить зі мною лише англійською і виправляє мої помилки м'яко! Далі."]
    run.write_text("const t = s => s;\n" + part + f"\nprocess.stdout.write(JSON.stringify({json.dumps(texts)}.map(x => helperWords({{ text: x }}))));",
                   encoding="utf-8")
    r = subprocess.run([node, str(run)], capture_output=True, text=True, encoding="utf-8", timeout=60)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    assert got[0] == "Ти кухар. Пропонуй прості рецепти з того, що є вдома."     # too short a first sentence: on
    assert got[1] == "Your own helper." and got[2] == "Коротко."
    assert got[3].endswith("…") and len(got[3]) <= 121
    assert got[4] == "Ти вчитель англійської, який говорить зі мною лише англійською і виправляє мої помилки м'яко!"


def _wait():
    async def wait(pilot, cond):
        for _ in range(200):
            await pilot.pause(0.05)
            if cond():
                return
        raise AssertionError("timeout")
    return wait


def test_terminal_f6_makes_a_helper_and_its_questions_become_buttons(tmp_path, monkeypatch):
    from textual.widgets import Button, Input, TextArea

    from lanterna.tui import ChoiceScreen, HelperScreen, LanternaApp
    api, bodies = _api(tmp_path, monkeypatch)
    api.settings.onboarded, api.settings.update_check, api.settings.mode, api.settings.sync_asked = True, False, "local", True
    wait = _wait()

    async def go():
        app = LanternaApp(api=api)
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause(0.3)
            chat = app.screen
            await pilot.press("f6")
            await wait(pilot, lambda: isinstance(app.screen, ChoiceScreen) and app.screen.query("#choices"))
            assert [o.id for o in app.screen.query_one("#choices").options] == ["-", "tutor", "translator", "proofreader", "+"]
            await pilot.press("end", "enter")                                    # «New helper» at the bottom
            await wait(pilot, lambda: isinstance(app.screen, HelperScreen) and app.screen.query("#hpname"))
            scr = app.screen
            scr.query_one("#yes", Button).press()                               # no name: it says so and stays
            await wait(pilot, lambda: "name" in str(scr.query_one("#hperr").render()))
            assert api.helpers() == [] and app.screen is scr
            scr.query_one("#hpname", Input).value = "[Кухар]"                  # square brackets stay as written
            scr.query_one("#hptext", TextArea).load_text("Ти кухар. Пропонуй прості рецепти.")
            scr.query_one("#hpex0", Input).value = "Що зварити з [яєць]?"
            scr.query_one("#yes", Button).press()
            await wait(pilot, lambda: app.screen is chat and chat.query(".idea-put"))
            hid = api.helpers()[0]["id"]
            assert api.helpers()[0]["name"] == "[Кухар]" and chat._new_role == hid
            put = chat.query_one(".idea-put", Button)
            assert str(put.label) == "Що зварити з [яєць]?" and not chat.query("#ideascam")
            put.press()
            await wait(pilot, lambda: chat.query_one("#composer", Input).value == "Що зварити з [яєць]?")
            await pilot.press("enter")
            await wait(pilot, lambda: chat.tid is not None and chat._stream is None and len(api.store.messages(chat.tid)) == 2)
            assert api.store.role(chat.tid) == hid
            assert "In this chat you are «[Кухар]»" in bodies[-1]["messages"][0]["content"]
            await pilot.press("f6")                                              # the list marks the chat's role
            await wait(pilot, lambda: isinstance(app.screen, ChoiceScreen) and app.screen.query("#choices"))
            labels = {o.id: str(o.prompt) for o in app.screen.query_one("#choices").options}
            assert labels[hid].endswith("[Кухар]  ✓") and "✓" not in labels["tutor"]
            await pilot.press("home", "enter")                                   # «No role»
            await wait(pilot, lambda: api.chat_role(chat.tid) == {"role": ""})
    asyncio.run(go())


def test_terminal_settings_change_and_delete_a_helper(tmp_path, monkeypatch):
    from textual.widgets import Button, Input

    from lanterna.tui import ChoiceScreen, ConfirmScreen, HelperScreen, LanternaApp, SettingsScreen
    api, _ = _api(tmp_path, monkeypatch)
    api.settings.onboarded, api.settings.update_check, api.settings.mode, api.settings.sync_asked = True, False, "local", True
    hid = api.save_helper(CHEF)["helper"]["id"]
    tid = api.new_thread()["id"]
    api.set_chat_role(tid, hid)
    wait = _wait()

    async def go():
        app = LanternaApp(api=api)
        async with app.run_test(size=(110, 60)) as pilot:
            await pilot.pause(0.3)
            app.screen.action_settings()
            await wait(pilot, lambda: isinstance(app.screen, SettingsScreen) and app.screen.query("#helpers"))
            settings = app.screen
            settings.query_one("#helpers", Button).press()
            await wait(pilot, lambda: isinstance(app.screen, ChoiceScreen) and app.screen.query("#choices"))
            assert [o.id for o in app.screen.query_one("#choices").options] == ["+", hid]
            await pilot.press("down", "enter")
            await wait(pilot, lambda: isinstance(app.screen, HelperScreen) and app.screen.query("#hpname"))
            scr = app.screen
            assert scr.query_one("#hpname", Input).value == "Кухар" and scr.query_one("#hpex1", Input).value == "Швидкий сніданок"
            scr.query_one("#hpname", Input).value = "Шеф"
            scr.query_one("#yes", Button).press()
            await wait(pilot, lambda: app.screen is settings and api.helpers()[0]["name"] == "Шеф")
            assert api.chat_role(tid)["name"] == "Шеф"
            settings.query_one("#helpers", Button).press()
            await wait(pilot, lambda: isinstance(app.screen, ChoiceScreen) and app.screen.query("#choices"))
            await pilot.press("down", "enter")
            await wait(pilot, lambda: isinstance(app.screen, HelperScreen) and app.screen.query("#del"))
            app.screen.query_one("#del", Button).press()
            await wait(pilot, lambda: isinstance(app.screen, ConfirmScreen))
            assert "«Шеф»" in app.screen.question
            app.screen.query_one("#yes", Button).press()
            await wait(pilot, lambda: app.screen is settings and api.helpers() == [])
            assert api.chat_role(tid) == {"role": ""}
    asyncio.run(go())


# ---------------------------------------------------------------- the words
HELPER_STRINGS = [
    "My helpers", "New helper", "Change the helper", "Icon", "Instructions", "For example: Chef", "Example questions (optional)",
    "They show as buttons in a new chat with this helper.", "Give the helper a name.", "You already have a helper with this name.",
    "You already have {n} helpers. Delete one first.", "Delete the helper «{name}»? Chats with it go on without a role.",
    "Your own helpers: make, change or delete them in Settings → Chats.", "{name} answers in this chat. Try one:", "Deleted",
    "There is no role or helper called «{name}». You have: {list}.", "{n} helpers",
    "F6 picks the role of the open chat: Tutor, Translator, Proofreader, one of your own helpers or none.",
    "A role changes how Lanterna answers in one chat: Tutor, Translator, Proofreader or one of your own helpers. Pick it with the {i} button under the message box.",
]
WINDOW_STRINGS = ["A helper is a role you write yourself: for example a chef, an English teacher or a fitness coach. Sync takes it to your other computers too.",
                  "Change this helper", "No helpers yet.", "Question {n}", "Your own helper.", "«{name}» answers in this chat.",
                  "Pick a question or write your own."]


def test_every_new_string_is_translated():
    from lanterna import tui
    for s in HELPER_STRINGS + [tui.HELPER_HINT, tui.HELPERS_ABOUT] + list(tui.ICON_NAMES.values()):
        assert i18n._T[s]["uk"] and i18n._T[s]["it"], s
        for lang in i18n.FILE_LANGS:
            assert i18n.catalog(lang).get(s), (lang, s)
    body = JS[JS.index("const STR = {"):JS.index("let LANG")]
    for s in WINDOW_STRINGS:
        assert re.search(r'^  ' + re.escape(json.dumps(s, ensure_ascii=False)) + r': \{ uk: "[^"]+", it: "[^"]+" \},$', body, re.M), s
        for lang in i18n.FILE_LANGS:
            assert i18n.catalog(lang).get(s), (lang, s)
    assert i18n.t("{n} helpers", "uk", n=3) == "3 помічники" and i18n.t("{n} helpers", "en", n=1) == "1 helper"
    assert i18n.t("You already have {n} helpers. Delete one first.", "uk", n=30) == "У тебе вже 30 помічників. Спершу видали одного."
    assert i18n.t("{n} helpers", "pl", n=5) == "5 pomocników"
    # the old sentences are gone: the new ones say there are helpers too
    for old in ("A role changes how Lanterna answers in one chat: Tutor, Translator or Proofreader. Pick it with the {i} button under the message box.",
                "F6 changes the role of the open chat: Tutor, Translator, Proofreader or none."):
        assert old not in i18n._T and all(old not in i18n.catalog(lang) for lang in i18n.FILE_LANGS)
    uk = " ".join(v["uk"] if isinstance(v["uk"], str) else " ".join(v["uk"]) for k, v in i18n._T.items() if k in HELPER_STRINGS)
    assert not re.search(r"\b(сам|сама|зробив|зробила|створив|створила)\b", uk)    # "ти", and no he or she


def test_lanterna_knows_its_helpers():
    from lanterna import selfhelp
    about = selfhelp.about("uk")
    assert "«Новий помічник»" in about and "«Мої помічники»" in about and "F6" in about and "--role" in about
