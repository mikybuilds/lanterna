"""Round 182 (1.1.12b18): a long chat doesn't forget, and the phone app is easy to use.

The user's words (07.12): the gym chat forgot which week and day it was, and said it «wrote it into the diary» when
nothing was written; the phone app had no way back out of a chat. Now:
- every chat has its memory: notes the model keeps up to date (chat_notes) and files like a training diary
  (pinned_file), shown to the model with every message, synced, kept in backups, seen and changed by the user on the
  computer (window, terminal) and on the phone;
- the model can search all of the chat's own messages, also the old ones it no longer sees (search_this_chat);
- the user's earlier messages carry their time ([Wed 02.12 18:40]), and the summary of a long chat keeps every number
  and date;
- «I wrote it into your diary» with no tool call is caught like any other false claim;
- the phone app: a header with Back that never scrolls away, a swipe back, nothing under the island or the home bar,
  search, rename, delete, role, copy, answer again, stop, photos and files, the chat's memory.
"""
import asyncio
import base64
import datetime as dt
import io
import json
import re
import time
import zipfile
from pathlib import Path

import httpx
import pytest

from lanterna import backup, chat, gui, phoneapp, sync
from lanterna.chat import Conversation
from lanterna.discovery import Candidate
from lanterna.providers import ToolCall, ToolCalls
from lanterna.router import Router
from lanterna.store import MAX_NOTES, MAX_PIN_FILES, Store, clean_pins
from lanterna.tools import READ_ONLY_TOOLS, PrivateBox, Toolbox
from test_round_147 import _Fake
from test_round_164 import _api as _api_http, _wait
from test_round_178 import _base, _call, _model, _on, _pair, pa  # noqa: F401  (pa: the fixture)

ROOT = Path(__file__).parents[1]
SRC = ROOT / "src" / "lanterna"
PHONE_JS = (SRC / "phone_app" / "app.js").read_text(encoding="utf-8")
PHONE_CSS = (SRC / "phone_app" / "style.css").read_text(encoding="utf-8")
WIN_JS = (SRC / "ui" / "app.js").read_text(encoding="utf-8")
GYM = {"notes": "Програма: 12 тижнів\nЗараз: тиждень 3, далі день 2",
       "files": [{"name": "Щоденник залу", "text": "01.12 Пн, тиждень 3 день 1: жим 60×8", "at": 1.0}]}


# ---------------------------------------------------------------- the store: kept, cleaned, synced, backed up
def test_a_chat_keeps_its_notes_and_files_and_they_are_cleaned(tmp_path):
    st = Store(tmp_path / "t.db")
    tid = st.new_thread("Зал")
    assert st.pins(tid) == {"notes": "", "files": []}
    got = st.set_pins(tid, {"notes": "x" * (MAX_NOTES + 50), "files": [
        {"name": "a/b:c", "text": "1"}, {"name": "A B C", "text": "dup"}, {"name": "", "text": "no name"},
        *({"name": f"f{i}", "text": ""} for i in range(20))]})
    assert len(got["notes"]) == MAX_NOTES and len(got["files"]) == MAX_PIN_FILES
    assert got["files"][0]["name"] == "a b c" and [f["name"] for f in got["files"]].count("A B C") == 0
    assert Store(tmp_path / "t.db").pins(tid) == got                      # it stays after a restart
    priv = st.new_private()                                                # a private chat: in memory only
    st.set_pins(priv, GYM)
    assert st.pins(priv)["notes"] == GYM["notes"]
    assert clean_pins("broken") == {"notes": "", "files": []}


def test_notes_and_files_sync_newest_wins_and_a_rename_elsewhere_keeps_them(tmp_path):
    a, b = Store(tmp_path / "a.db"), Store(tmp_path / "b.db")
    tid = a.new_thread("Зал")
    a.set_pins(tid, GYM)
    b.import_sync(sync.merge(b.export_sync(), a.export_sync()))
    tb = b.threads()[0]["id"]
    assert b.pins(tb) == a.pins(tid)
    time.sleep(0.01)
    b.set_pins(tb, {**GYM, "notes": "Зараз: тиждень 4"})                  # changed on the phone's computer…
    time.sleep(0.01)
    a.rename(tid, "Зал 2026")                                              # …renamed here: both stay
    merged = sync.merge(a.export_sync(), b.export_sync())
    a.import_sync(merged)
    b.import_sync(merged)
    assert a.pins(tid)["notes"] == b.pins(tb)["notes"] == "Зараз: тиждень 4"
    assert a.threads()[0]["title"] == b.threads()[0]["title"] == "Зал 2026"


def test_a_backup_brings_the_memory_back(tmp_path):
    st = Store(tmp_path / "t.db")
    tid = st.new_thread("Зал")
    st.set_pins(tid, GYM)
    data = backup.snapshot(st)["data"]
    fresh = Store(tmp_path / "fresh.db")
    assert fresh.restore(data)["chats"] == 1
    assert fresh.pins(fresh.threads()[0]["id"])["files"][0]["name"] == "Щоденник залу"


# ---------------------------------------------------------------- the model's tools
def _box(tmp_path, at=None):
    st = Store(tmp_path / "t.db")
    tid = st.new_thread("Зал")
    box = Toolbox(st)
    box.thread = lambda: tid
    return st, tid, box


def test_chat_notes_and_pinned_file_write_what_the_model_says(tmp_path):
    st, tid, box = _box(tmp_path)
    assert "saved" in box.run("chat_notes", json.dumps({"notes": "Зараз: тиждень 3, день 2"}))
    assert st.pins(tid)["notes"] == "Зараз: тиждень 3, день 2"
    run = lambda **a: box.run("pinned_file", json.dumps(a))               # noqa: E731
    assert "saved" in run(action="append", name="Щоденник залу", text="01.12 Пн: жим 60×8")
    assert "saved" in run(action="append", name="щоденник залу", text="03.12 Ср: тяга 90×5")   # any case
    assert st.pins(tid)["files"][0]["text"] == "01.12 Пн: жим 60×8\n03.12 Ср: тяга 90×5"
    assert "saved" in run(action="replace", name="Щоденник залу", old="тяга 90×5", new="тяга 95×5")
    assert run(action="replace", name="Щоденник залу", old="немає такого", new="x").startswith("Error")
    assert "95×5" in run(action="read", name="Щоденник залу")
    assert run(action="read", name="Інше").startswith("Error: no pinned file")
    assert "saved" in run(action="write", name="План", text="Тиждень 1: …")
    assert [f["name"] for f in st.pins(tid)["files"]] == ["Щоденник залу", "План"]
    long = "\n".join(f"рядок {i}" for i in range(3000))
    run(action="write", name="План", text=long)
    part = run(action="read", name="План")
    assert part.endswith("рядок 2999") and "start=0" in part              # a long file: its end, and how to read on
    assert run(action="read", name="План", start=0).split("\n", 1)[1].startswith("рядок 0")
    # no chat (a regular task): it says so instead of writing anywhere
    box.thread = lambda: 0
    assert box.run("chat_notes", '{"notes": "x"}').startswith("Error")


def test_search_this_chat_finds_old_messages_with_their_dates(tmp_path):
    st, tid, box = _box(tmp_path)
    for i in range(60):
        st.add(tid, "user", f"повідомлення {i}" + (" — жим лежачи 70 кг" if i == 3 else ""))
    out = box.run("search_this_chat", json.dumps({"words": "жим лежачи"}))
    assert "#4 [" in out and "70 кг" in out and "60 messages" in out
    when = dt.datetime.fromtimestamp(st.messages(tid)[3]["at"]).strftime("%d.%m.%Y")
    assert when in out
    assert "No message" in box.run("search_this_chat", '{"words": "плавання"}')
    assert "search_this_chat" in READ_ONLY_TOOLS                          # it only looks
    assert {"chat_notes", "pinned_file"}.isdisjoint(READ_ONLY_TOOLS)


def test_a_private_chat_keeps_its_memory_tools(tmp_path):
    st, _, box = _box(tmp_path)
    names = {s["function"]["name"] for s in PrivateBox(box).schemas()}
    assert {"chat_notes", "pinned_file", "search_this_chat"} <= names and "search_chats" not in names


# ---------------------------------------------------------------- what the model sees
def _conv(pins=None, history=(), provider="groq", **kw):
    st = Store(":memory:") if False else None                             # noqa: F841
    fake = _Fake([["ок"]])
    router = Router([Candidate(provider, "m", 50)], client_for=lambda pid: fake)
    router.current = router.candidates[0]
    return Conversation(router, history=list(history), toolbox=kw.pop("toolbox", None), pins=pins, **kw)


def test_the_model_sees_the_memory_with_every_message(tmp_path):
    st, tid, box = _box(tmp_path)
    c = _conv(GYM, toolbox=box)
    system = c._messages("Що сьогодні?")[0]["content"]
    assert chat.PINS_GUIDE in system and "Зараз: тиждень 3, далі день 2" in system and "Щоденник залу" in system
    assert "01.12 Пн, тиждень 3 день 1" in system
    # an empty memory: the model is told to start one
    assert "Pinned in this chat: nothing yet" in _conv({"notes": "", "files": []}, toolbox=box)._messages("x")[0]["content"]
    # a plain chat without tools (or a second opinion) gets none of it
    assert chat.PINS_GUIDE not in _conv(GYM)._messages("x")[0]["content"]


def test_a_long_file_shows_its_end_within_the_budget_of_a_free_plan():
    diary = "\n".join(f"{d:02d}.12 тренування {d}" for d in range(1, 31)) * 40
    note = chat.pins_note({"notes": "", "files": [{"name": "Щоденник", "text": diary, "at": 1}]}, "groq")
    assert len(note) < chat.PIN_BUDGET["groq"] + 600
    assert note.rstrip().endswith("30.12 тренування 30") and "read them with pinned_file" in note
    assert len(chat.pins_note({"notes": "", "files": [{"name": "Щоденник", "text": diary}]}, "gemini")) > 20000


def test_earlier_user_messages_carry_their_time_and_nothing_else_goes_out():
    at = dt.datetime(2026, 12, 2, 18, 40).timestamp()
    c = _conv(history=[{"role": "user", "content": "День 1 зроблено", "at": at}, {"role": "assistant", "content": "Супер"}])
    msgs = c._messages("А сьогодні?")
    assert msgs[1] == {"role": "user", "content": "[Wed 02.12 18:40] День 1 зроблено"}
    assert all("at" not in m for m in msgs) and msgs[-1]["content"] == "А сьогодні?"
    assert chat.strip_time_tag("[Wed 02.12 18:40] Привіт") == "Привіт"
    assert chat.strip_time_tag("Так [Wed 02.12 18:40]") == "Так [Wed 02.12 18:40]"


def test_the_summary_keeps_every_number_and_date():
    got = []

    def quick(messages):
        got.append(messages)
        return "summary"
    msgs = [{"role": "user", "content": "жим 60×8 " * 300, "at": dt.datetime(2026, 12, 1, 9, 0).timestamp()}]
    assert chat.summarize(quick, "", msgs) == "summary"
    system, body = got[0][0]["content"], got[0][1]["content"]
    assert "EVERY number" in system and "600 words" in system
    assert "[Tue 01.12 09:00] user:" in body and len(body) > 1500           # messages are cut at 2000, not 1000


# ---------------------------------------------------------------- a false «I wrote it into your diary»
@pytest.mark.parametrize("said", ["Записав твоє тренування в щоденник ✅", "Я додав це у нотатки розмови",
                                  "I've logged it in your diary.", "Ho annotato tutto nel diario"])
def test_writing_into_the_diary_without_a_tool_is_caught(said):
    phrase = chat.claim_phrase(said, [])
    assert phrase and chat.claim_tools(phrase, ["chat_notes", "pinned_file", "remember"]) == {"chat_notes", "pinned_file"}
    assert chat.false_claim(said, []) == chat.NOTHING_RAN
    assert chat.claim_phrase(said, ["pinned_file"]) == ""                  # the tool did it: true
    assert chat.claim_phrase(said, ["pc_move"]) != ""                       # another tool doesn't make it true


def test_a_diary_claim_makes_the_model_write_it_for_real(tmp_path, monkeypatch):
    from test_round_144 import _api
    api = _api(tmp_path, monkeypatch)
    tid = api.store.new_thread("Зал")
    calls = ToolCalls([ToolCall("c1", "pinned_file", json.dumps({"action": "append", "name": "Щоденник",
                                                                  "text": "07.12 Пн: присід 85×5"}))])
    fake = _Fake([["Записав у щоденник: присід 85×5."], [calls], ["Записав у щоденник: присід 85×5."]])
    router = Router([Candidate("groq", "fake-model", 50)], client_for=lambda pid: fake)
    router.current = router.candidates[0]
    monkeypatch.setattr(api, "_get_router", lambda refresh=False: router)
    sid = api.send(tid, "Присід 85×5, запиши")["stream"]
    for _ in range(300):
        if api.poll(sid)["done"]:
            break
        time.sleep(0.02)
    assert api.store.pins(tid)["files"][0]["text"] == "07.12 Пн: присід 85×5"
    assert "⚠️" not in api.store.messages(tid)[-1]["content"]


def test_a_note_the_model_saves_reaches_it_next_time(tmp_path, monkeypatch):
    api, bodies = _api_http(tmp_path, monkeypatch)
    tid = api.store.new_thread("Зал")
    api.store.set_pins(tid, GYM)
    sid = api.send(tid, "Що в мене далі?")["stream"]
    for _ in range(200):
        if api.poll(sid)["done"]:
            break
        time.sleep(0.03)
    system = bodies[-1]["messages"][0]["content"]
    assert "Зараз: тиждень 3, далі день 2" in system and "01.12 Пн, тиждень 3 день 1" in system
    names = {t["function"]["name"] for t in bodies[-1].get("tools") or []}
    assert {"chat_notes", "pinned_file", "search_this_chat"} <= names


# ---------------------------------------------------------------- the user's side: window, terminal
def test_the_window_reads_and_changes_the_memory(tmp_path, monkeypatch):
    from test_round_144 import _api
    api = _api(tmp_path, monkeypatch)
    tid = api.store.new_thread("Зал")
    assert {"pins", "save_pin_notes", "save_pin_file", "delete_pin_file", "add_pin_file"} <= gui.METHODS
    assert api.save_pin_notes(tid, "Тиждень 3")["notes"] == "Тиждень 3"
    assert api.save_pin_notes(tid, "x" * (MAX_NOTES + 1)) == {"ok": False, "error": "too_long", "limit": MAX_NOTES}
    assert api.save_pin_file(tid, "", "x")["error"] == "no_name"
    assert api.save_pin_file(tid, "Щоденник", "01.12")["ok"]
    assert api.save_pin_file(tid, "щоденник", "x")["error"] == "exists"     # a second one of the same name
    r = api.save_pin_file(tid, "Щоденник залу", "01.12\n03.12", old="Щоденник")   # renamed and changed
    assert [f["name"] for f in r["files"]] == ["Щоденник залу"] and r["files"][0]["text"] == "01.12\n03.12"
    assert api.save_pin_file(tid, "Інше", "", old="Немає")["error"] == "missing"
    txt = {"name": "plan.txt", "data": base64.b64encode("Тиждень 1\nТиждень 2".encode()).decode()}
    assert api.add_pin_file(tid, txt)["files"][-1] == {**api.pins(tid)["files"][-1], "name": "plan", "text": "Тиждень 1\nТиждень 2"}
    doc = io.BytesIO()
    with zipfile.ZipFile(doc, "w") as z:
        z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                   "<w:body><w:p><w:r><w:t>Мета: 100 кг</w:t></w:r></w:p></w:body></w:document>")
    r = api.add_pin_file(tid, {"name": "Мета.docx", "data": base64.b64encode(doc.getvalue()).decode()})
    assert r["ok"] and "Мета: 100 кг" in r["files"][-1]["text"]
    png = {"name": "x.png", "data": base64.b64encode(b"\x89PNG\r\n\x1a\n\x00\x00").decode()}
    assert api.add_pin_file(tid, png) == {"ok": False, "error": "not_text"}
    assert api.delete_pin_file(tid, "plan")["ok"] and api.delete_pin_file(tid, "plan")["error"] == "missing"
    assert api.pins(999)["files"] == [] and api.save_pin_notes(999, "x")["error"] == "no_chat"
    # the window: a button in the chat's header with the count, and a dialog with notes and files
    assert 'id="memory-chat"' in WIN_JS and "async function chatMemory(" in WIN_JS
    for call in ("api.pins(", "api.save_pin_notes(", "api.save_pin_file(", "api.delete_pin_file(", "api.add_pin_file("):
        assert call in WIN_JS, call


def test_the_terminal_shows_and_saves_the_memory(tmp_path, monkeypatch):
    from textual.widgets import Button, Input, Select, TextArea

    from lanterna.tui import CHAT_COMMANDS, LanternaApp, MemoryScreen
    api, _ = _api_http(tmp_path, monkeypatch)
    api.settings.onboarded, api.settings.update_check, api.settings.mode, api.settings.sync_asked = True, False, "local", True
    tid = api.store.new_thread("Зал")
    api.store.add(tid, "user", "Привіт")
    api.store.set_pins(tid, GYM)
    assert ("Chat memory", "chat_memory", "") in CHAT_COMMANDS
    wait = _wait()

    async def go():
        app = LanternaApp(api=api)
        async with app.run_test(size=(120, 50)) as pilot:
            await pilot.pause(0.3)
            chat_screen = app.screen
            chat_screen.tid = tid
            chat_screen.action_chat_memory()
            await wait(pilot, lambda: isinstance(app.screen, MemoryScreen) and app.screen.query("#memnotes"))
            scr = app.screen
            assert scr.query_one("#memnotes", TextArea).text == GYM["notes"]
            scr.query_one("#memfile", Select).value = "Щоденник залу"
            await wait(pilot, lambda: scr.query_one("#memfname", Input).value == "Щоденник залу")
            scr.query_one("#memftext", TextArea).load_text(GYM["files"][0]["text"] + "\n03.12 Ср: тяга 90×5")
            scr.query_one("#memnotes", TextArea).load_text("Зараз: тиждень 3, далі день 3")
            scr.query_one("#yes", Button).press()
            await wait(pilot, lambda: app.screen is chat_screen)
            m = api.pins(tid)
            assert m["notes"] == "Зараз: тиждень 3, далі день 3" and m["files"][0]["text"].endswith("тяга 90×5")
    asyncio.run(go())


# ---------------------------------------------------------------- the phone
def test_the_phone_does_everything_with_a_chat(pa):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    _model(api, [["Записала."], ["Ще раз."], ["Бачу фото."]])
    tid = api.store.new_thread("Зал: програма")
    api.store.add(tid, "user", "жим 60×8")
    api.store.add(tid, "assistant", "ок")
    c = lambda call, **a: httpx.post(f"{_base(api)}/api/{call}", json=a, headers={"Authorization": "Bearer " + token}, timeout=20).json()  # noqa: E731
    assert c("search", q="60×8")["threads"][0]["id"] == tid
    m = c("messages", tid=tid)
    assert m["title"] == "Зал: програма" and m["pins"] == 0 and m["messages"][0]["at"] > 0
    assert c("rename", tid=tid, title="  Зал  2026 ")["ok"] and api.store.thread(tid)["title"] == "Зал 2026"
    roles = c("roles")["roles"]
    assert {"tutor", "translator", "proofreader"} <= {r["id"] for r in roles}
    assert c("set_role", tid=tid, role="tutor") == {"ok": True, "role": "tutor"} and api.store.role(tid) == "tutor"
    assert c("pin_notes", tid=tid, notes="Тиждень 3")["notes"] == "Тиждень 3"
    assert c("pin_file", tid=tid, name="Щоденник", text="01.12")["ok"]
    up = {"name": "plan.txt", "data": base64.b64encode(b"Week 1").decode()}
    assert c("pin_upload", tid=tid, file=up)["files"][-1]["name"] == "plan"
    assert c("pins", tid=tid)["limits"]["files"] == MAX_PIN_FILES and c("messages", tid=tid)["pins"] == 3
    assert c("pin_delete", tid=tid, name="plan")["ok"]
    # an answer, then the same question again: the old answer goes, a new one comes
    r = c("send", tid=tid, text="Сьогодні день 2")

    def done(sid):
        for _ in range(300):
            p = c("poll", sid=sid, offset=0)
            if p.get("done"):
                return p
            time.sleep(0.02)
    done(r["stream"])
    n = len(api.store.messages(tid))
    done(c("send", tid=tid, again=True)["stream"])
    assert len(api.store.messages(tid)) == n and api.store.messages(tid)[-1]["content"] == "Ще раз."
    # a photo from the phone goes with the message
    from PIL import Image
    pic = io.BytesIO()
    Image.new("RGB", (40, 30), "orange").save(pic, "JPEG")
    big = base64.b64encode(pic.getvalue()).decode()
    p = done(c("send", tid=tid, text="Що на фото?", files=[{"name": "IMG_1.jpg", "data": big}])["stream"])
    assert "IMG_1.jpg" in api.messages(tid)[-1]["content"]                # (the made-up model can't see photos:
    assert "photos" in p["error"]                                          # the phone shows why)
    # a chat deleted on the computer meanwhile: the phone is told so, not an error
    assert c("delete", tid=tid)["ok"] and not api.store.thread(tid)
    assert c("messages", tid=tid) == {"error": "chat"} and c("pins", tid=tid) == {"error": "chat"}


def test_only_a_paired_phone_may_send_a_big_message(pa):  # noqa: F811
    api, _, _ = pa
    _on(api)
    token = _pair(api)["token"]
    body = json.dumps({"tid": 0, "text": "x", "files": [{"name": "a.txt", "data": "QQ==" * 40_000}]})
    try:                                                                   # no token: the big body isn't even read
        code = httpx.post(_base(api) + "/api/send", content=body, headers={"Content-Type": "application/json"}).status_code
    except httpx.HTTPError:                                                # (it may stop listening before the end)
        code = 413
    assert code == 413
    r = httpx.post(_base(api) + "/api/send", content=body,
                   headers={"Content-Type": "application/json", "Authorization": "Bearer " + token}, timeout=20)
    assert r.status_code == 200
    assert phoneapp.MAX_FILES_BODY >= 4 * 8 * 1024 * 1024 * 4 // 3


def test_the_phone_app_is_built_for_a_phone():
    # the frame: a header that never scrolls away, room for the island and the home bar, no zoom while typing
    assert "env(safe-area-inset-top)" in PHONE_CSS and "env(safe-area-inset-bottom)" in PHONE_CSS
    assert re.search(r"main \{[^}]*position: fixed", PHONE_CSS) and "visualViewport" in PHONE_JS
    assert re.search(r"\.field \{[^}]*font: 400 16px", PHONE_CSS)
    # going back: the header's Back, a swipe from the left edge, Android's back button (history)
    assert 'id="back"' in PHONE_JS and "touchstart" in PHONE_JS and "popstate" in PHONE_JS and "pushState" in PHONE_JS
    for call in ("search", "rename", "delete", "roles", "set_role", "pins", "pin_notes", "pin_file", "pin_delete",
                 "pin_upload"):
        assert f'call("{call}"' in PHONE_JS, call
        assert call in phoneapp.CALLS
    assert "again: true" in PHONE_JS and "navigator.clipboard" in PHONE_JS and 'call("stop"' in PHONE_JS
    assert "toDataURL(\"image/jpeg\"" in PHONE_JS                         # photos are made smaller on the phone
    html = (SRC / "phone_app" / "index.html").read_text(encoding="utf-8")
    assert "img-src 'self' data: blob:" in html


def test_the_demo_reaches_the_memory():
    demo = (ROOT / "tools" / "ui_demo.py").read_text(encoding="utf-8")
    for name in ("pins", "save_pin_notes", "save_pin_file", "delete_pin_file", "add_pin_file"):
        assert f'"{name}"' in demo


def test_the_terminal_memory_text_is_translated():
    from lanterna import i18n, tui
    for lang in ("uk", "it", *i18n.FILE_LANGS):
        assert i18n.t(tui.MEMORY_ABOUT, lang) != tui.MEMORY_ABOUT, lang


def test_where_the_user_is_goes_to_the_chats_notes_not_to_lasting_memory():
    from lanterna import tools
    assert "chat_notes, not remember" in chat.PINS_GUIDE
    assert "that goes in chat_notes" in Path(tools.__file__).read_text(encoding="utf-8")
