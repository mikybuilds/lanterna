"""Round 169 (1.1.12b1): the morning summary as one card of the day, and regular tasks with a short name.

The user's screenshot: a column of the same notes day after day ("nothing for today"), the model's name on top of
a chat no model wrote, a fog emoji that Windows draws like wind, and a task listed as the model's instructions
("Check the new free game in Epic Games Store and tell Mia")."""
import datetime as dt
import json
from pathlib import Path

from lanterna import i18n, keys, morning, tasks
from lanterna.store import Store

UI = Path(__file__).parents[1] / "src" / "lanterna" / "ui"


def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


def test_the_card_has_the_day_the_weather_and_todays_plans_by_time(tmp_path):
    s = Store(tmp_path / "t.db")
    now = dt.datetime(2026, 12, 6, 8, 0)
    s.add_task("Перевіряти нову безкоштовну гру в Epic Games Store і повідомляти Міці", "day", "18:05", 0, "",
               dt.datetime(2026, 12, 6, 18, 5).timestamp())
    s.add_reminder("Таблетки", dt.datetime(2026, 12, 6, 9, 0).timestamp(), "day")
    s.add_reminder("Завтра", dt.datetime(2026, 12, 7, 9, 0).timestamp())
    w = lambda city, lang: {"place": "Ferrara", "tmin": 0, "tmax": 9, "rain": 0, "code": 45}   # noqa: E731
    c = morning.card(s, "Міку", "Ferrara", "uk", now, weather=w)
    assert c["day"] == "неділя, 06.12" and c["hello"] == "Доброго ранку, Міку!"
    assert c["weather"] == {"place": "Ferrara", "tmin": 0, "tmax": 9, "rain": 0, "sky": "fog"}
    assert [(x["at"], x["kind"], x["text"]) for x in c["items"]] == [
        ("09:00", "reminder", "Таблетки"), ("18:05", "task", "Перевіряти нову безкоштовну гру в Epic Games Store")]
    assert c["items"][0]["repeat"] is True and c["more"] == 0
    assert morning.view(morning.keep(c))["items"] == c["items"]


def test_the_sky_by_weather_code():
    kinds = {code: morning.sky_kind(code) for code in (0, 2, 3, 45, 48, 53, 61, 81, 73, 86, 95, 99)}
    assert kinds == {0: "clear", 2: "partly", 3: "cloudy", 45: "fog", 48: "fog", 53: "rain", 61: "rain", 81: "rain",
                     73: "snow", 86: "snow", 95: "storm", 99: "storm"}
    assert morning.sky_kind(None) == ""
    html = (UI / "index.html").read_text(encoding="utf-8")
    for sym in ("i-sun", "i-wx-partly", "i-cloud", "i-wx-fog", "i-wx-rain", "i-wx-snow", "i-wx-storm"):
        assert f'id="{sym}"' in html                       # the window draws its own icons, not emoji


def test_a_card_kept_with_a_message_is_checked_before_the_window_draws_it():
    assert morning.view("") == {} and morning.view("{}") == {} and morning.view("not json") == {}
    assert morning.view(json.dumps({"read": [], "found": []})) == {}             # web sources, not a card
    raw = json.dumps({"morning": {"v": 1, "day": "x" * 99, "hello": "Hi", "weather": {"place": "P", "tmin": "<b>",
                                  "tmax": 3, "rain": None, "sky": "<img>"},
                                  "items": [{"at": "<script>", "text": "t", "kind": "evil"}, "junk"], "more": True}})
    v = morning.view(raw)
    assert v["weather"] == {"place": "P", "tmin": None, "tmax": 3, "rain": None, "sky": ""}
    assert v["items"] == [{"at": "--:--", "text": "t", "kind": "reminder", "repeat": False}]
    assert len(v["day"]) == 40 and v["more"] == 0


def test_weather_that_did_not_come_says_so_and_a_failing_lookup_never_stops_the_note(tmp_path):
    s = Store(tmp_path / "t.db")
    now = dt.datetime(2026, 12, 6, 8, 0)
    c = morning.card(s, "", "Nowhere", "en", now, weather=lambda *a: None)
    assert c["weather"] == {"place": "Nowhere", "error": True}
    assert "Couldn't get the weather for Nowhere" in morning.text(c, "en")
    assert morning.card(s, "", "Kyiv", "en", now, weather=lambda *a: 1 / 0)["weather"]["error"]
    assert morning.card(s, "", "", "en", now)["weather"] is None


def test_todays_card_takes_the_place_of_yesterdays_but_never_of_a_talk(tmp_path, monkeypatch):
    from lanterna import app as appmod
    api = _api(tmp_path, monkeypatch)
    monkeypatch.setattr(appmod, "notify", lambda *a: None)
    api.save_settings({"morning": True, "morning_at": "07:30", "morning_city": ""})
    day = dt.datetime(2026, 12, 4, 7, 45)
    for d in range(3):
        assert api.check_morning(day + dt.timedelta(days=d))
    th = api.settings.morning_thread
    msgs = api.messages(th)
    assert len(msgs) == 1 and msgs[0]["morning"]["day"] == "Sunday, 06.12"
    api.store.add(th, "user", "and tomorrow?")                     # the user talked in that chat: it stays
    api.store.add(th, "assistant", "Tomorrow is Monday.", "groq · llama")
    api.check_morning(day + dt.timedelta(days=3))
    got = api.messages(th)
    assert [m["role"] for m in got] == ["assistant", "user", "assistant", "assistant"]
    assert got[-1]["morning"]["day"] == "Monday, 07.12" and got[2]["morning"] == {}


def test_the_window_draws_the_card_and_names_no_model_on_top():
    js = (UI / "app.js").read_text(encoding="utf-8")
    assert "function morningCard(d)" in js and "m.morning, m.own)" in js
    assert 'items.every(m => m.role === "assistant" && (m.morning && m.morning.items || m.own && m.own.kind))' in js
    assert "api.morning_card()" in js and "toast(await api.morning_preview()" not in js
    from lanterna import gui
    assert "morning_card" in gui.METHODS


def test_a_task_gets_a_short_name():
    assert tasks.title({"name": "Безкоштовна гра в Epic", "text": "довгий опис"}) == "Безкоштовна гра в Epic"
    assert tasks.title({"text": "перевіряти нову безкоштовну гру в Epic Games Store і повідомляти Міці"}) == \
        "Перевіряти нову безкоштовну гру в Epic Games Store"
    assert tasks.title({"text": "Weather and news"}) == "Weather and news"           # too short a first part
    long = tasks.title({"text": "word " * 30})
    assert len(long) <= 61 and long.endswith("…")


def test_the_model_names_a_task_and_lists_and_backups_keep_it(tmp_path, monkeypatch):
    from lanterna import backup
    from lanterna.tools import Toolbox
    api = _api(tmp_path, monkeypatch)
    tb = Toolbox(api.store, lang="uk")
    tool = next(x for x in tb.schemas() if x["function"]["name"] == "add_task")["function"]
    assert "name" in tool["parameters"]["required"] and "2-5" in tool["description"]
    out = tb.run("add_task", json.dumps({"what": "Check the new free game in Epic Games Store and tell Mia",
                                         "name": "Free game in Epic", "every": "day", "at": "18:05"}))
    assert out.startswith("Regular task #1 added")
    assert api.task_list()[0]["title"] == "Free game in Epic"
    assert "#1 Free game in Epic: Check the new free game" in tb.run("list_tasks", "{}")
    assert backup.snapshot(api.store)["data"]["tasks"][0]["name"] == "Free game in Epic"


def test_an_older_database_gets_the_name_column(tmp_path):
    import sqlite3
    db = sqlite3.connect(tmp_path / "old.db")
    db.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, text TEXT NOT NULL, every TEXT NOT NULL DEFAULT 'day', "
               "at TEXT NOT NULL DEFAULT '08:00', day INTEGER NOT NULL DEFAULT 0, only_if TEXT NOT NULL DEFAULT '', "
               "next REAL NOT NULL, last REAL NOT NULL DEFAULT 0, last_result TEXT NOT NULL DEFAULT '', "
               "paused INTEGER NOT NULL DEFAULT 0, thread INTEGER, created REAL)")
    db.execute("INSERT INTO tasks(text, next) VALUES ('old one', 1)")
    db.commit()
    db.close()
    s = Store(tmp_path / "old.db")
    assert s.tasks()[0]["name"] == "" and tasks.title(s.tasks()[0]) == "Old one"


def test_new_words_are_translated():
    for k in ("Good morning, {name}!", "Good morning!", "Today is {day}.", "Today:", "Today",
              "Nothing planned for today.", "Add a reminder", "Remind me", *morning.SKY_WORDS.values(),
              "chance of rain {n}%"):
        assert set(i18n._T[k]) == {"uk", "it"}, k
        for lang in i18n.FILE_LANGS:
            assert k in i18n.catalog(lang), (lang, k)
    assert "Reminders today:" not in i18n._T                    # the old words went with the old note
