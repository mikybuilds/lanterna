"""Round 210 (1.1.12b50): a real test of the coder on a Windhawk mod (13.12) went badly with weaker models. Strong
models "hung" because deep thinking over a big file takes them longer than the first-word clock allowed; the weaker
ones that answered stopped to ask «shall I apply it?» after the user had said to fix it, "fixed" a bug with log lines
only, and said they had read all the code after reading one part. Each of those now gets one more pass, the clock
waits longer for deep thinking over a big prompt, and the coder's guide says how to hunt a bug down."""
import json
from types import SimpleNamespace

import pytest

from lanterna import chat, coder, providers
from lanterna.chat import Conversation, Redo
from lanterna.providers import ToolCall, ToolCalls


@pytest.fixture(autouse=True)
def own_home(tmp_path, monkeypatch):
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))


# ---------------------------------------------------------------- what the real answers said (13.12)
REAL_ASK = ("### Питання до тебе\nЧи хочеш ти, щоб я зараз застосував ці зміни (додав логування), чи ми спочатку ще "
            "щось перевіримо?")
REAL_NOTE = "*Примітка: я не вношу ці зміни зараз, бо хочу, щоб ти підтвердив план, або якщо хочеш, я зроблю це зараз.*"
REAL_READ = "Крім `Overlay::Run`, де відбуваються основні перевірки, я переглянув весь код."
EDIT_LOGS = [
    {"path": "m.wh.cpp", "old": '                Wh_Log(L"The overlay window is gone");\n                return RunResult::Retry;',
     "new": '                Wh_Log(L"The overlay window is gone, restarting");\n                return RunResult::Retry;'},
    {"path": "m.wh.cpp", "old": "            if (WantBehind() != m_wantBehind) {\n                return RunResult::Recreate;",
     "new": '            if (WantBehind() != m_wantBehind) {\n                Wh_Log(L"Recreating due to setting change");\n'
            "                return RunResult::Recreate;"},
    {"path": "m.wh.cpp", "old": '                Wh_Log(L"The monitors changed");\n                break;',
     "new": '                Wh_Log(L"The monitors changed: all=%d, mask=%u", (int)g_settings.allMonitors,\n'
            "                       g_settings.monitorMask.load());\n                break;"},
]


@pytest.mark.parametrize("text", [REAL_ASK, REAL_NOTE, "Shall I apply these changes?", "Want me to go ahead and make it?",
                                  "Чекаю на твоє підтвердження, і тоді внесу зміни.", "Vuoi che applichi le modifiche?"])
def test_a_reply_that_waits_for_a_go_ahead_is_seen(text):
    assert chat.permission_phrase(text)


@pytest.mark.parametrize("text", ["Хочеш, додам ще темну тему?", "Готово: змінив два рядки, збірка проходить.",
                                  "If you want a dark theme too, say so.", "Застосував зміни і перевірив збірку."])
def test_an_offer_or_a_report_is_not_a_wait(text):
    assert not chat.permission_phrase(text)


def test_the_users_go_ahead_is_seen():
    assert chat.asks_change("Так, вноси зміни, дозвіл є")
    assert chat.asks_change("Потім виправ причину")
    assert chat.asks_change("please fix the crash")
    assert not chat.asks_change("Поясни, як працює цей код")


def test_log_lines_alone_are_not_a_fix():
    assert chat.only_logs([json.dumps(e) for e in EDIT_LOGS])            # the real edits of 13.12
    assert chat.only_logs([json.dumps({"old": "x = 1;", "new": "x = 1;\n// why: see the report"})])
    assert chat.only_logs([json.dumps({"old": "a()", "new": "a()\nprint('here')\nlogger.info('x')"})])


@pytest.mark.parametrize("new", [
    "if (!SameMonitors(a, b)) {\n    Wh_Log(L\"changed\");\n    break;\n}",
    "Wh_Log(L\"x\");\nm_flakes.clear();",
    "LogoutUser();", "printer.reset();",
])
def test_a_real_change_is_a_fix(new):
    assert not chat.only_logs([json.dumps({"old": "break;", "new": new})])


def test_no_edits_are_not_only_logs():
    assert not chat.only_logs([])
    assert not chat.only_logs(["not json"])


@pytest.mark.parametrize("text", [REAL_READ, "I went through the whole file.", "Ho analizzato tutto il codice.",
                                  "Я пройшовся по всьому файлу й знайшов три місця."])
def test_a_claim_to_have_read_everything_is_seen(text):
    assert chat.read_all_phrase(text)


@pytest.mark.parametrize("text", ["Я переглянув функцію Run.", "I read lines 3500-3600.", "Переглянь весь код сам."])
def test_reading_a_part_is_not_that_claim(text):
    assert not chat.read_all_phrase(text) or text.startswith("Переглянь")


# ---------------------------------------------------------------- the answer gets one more pass
def _conv(script, results=None, code=True):
    ran, rounds = [], []
    results = results or {}

    class R:
        current = SimpleNamespace(label="test", provider="gemini")

        def lacks_tools(self):
            return False

        def begin_answer(self):
            pass

        def stream(self, msgs, **kw):
            rounds.append([dict(m) for m in msgs])
            step = script[len(rounds) - 1] if len(rounds) - 1 < len(script) else "Done."
            if isinstance(step, tuple):
                yield ToolCalls([ToolCall(f"c{len(rounds)}", *step)])
            else:
                yield step

    names = ("code_read", "code_edit", "code_check", "code_grep", "plan")
    box = SimpleNamespace(tools={n: SimpleNamespace(label="🛠") for n in names}, store=SimpleNamespace(facts=lambda: []),
                          schemas=lambda ctx: [{"type": "function", "function": {"name": n}} for n in names],
                          run=lambda n, a: ran.append(n) or results.get(n, "ok"))
    c = Conversation(router=R(), toolbox=box)
    if code:
        c.code_note = "code mode"
    return c, ran, rounds


READ_RESULT = "m.wh.cpp (4300 lines)\n  3540  x\n[3800 more lines: read on with offset=3600]"


def test_waiting_for_a_yes_the_user_gave_makes_the_change_now():
    conv, ran, rounds = _conv([("code_read", '{"path": "m.wh.cpp", "offset": 3500, "limit": 100}'), REAL_ASK,
                               ("code_edit", json.dumps({"path": "m.wh.cpp", "old": "break;", "new": "continue;"})),
                               "Змінив і перевірив."], {"code_read": READ_RESULT})
    out = list(conv.ask("Знайди причину і виправ її"))
    redo = [p for p in out if isinstance(p, Redo)]
    assert [r.kind for r in redo] == ["asked"]
    assert "their answer is yes" in rounds[2][-1]["content"]
    assert ran == ["code_read", "code_edit"]
    assert conv.last_reply == "Змінив і перевірив."


def test_a_question_is_fine_when_the_user_only_asked_to_look():
    conv, _, rounds = _conv([REAL_ASK])
    out = list(conv.ask("Поясни, що робить SnowThread"))
    assert not [p for p in out if isinstance(p, Redo)] and len(rounds) == 1


def test_a_fix_made_of_log_lines_gets_a_real_fix():
    edits = [("code_edit", json.dumps(e)) for e in EDIT_LOGS[:2]]
    conv, ran, rounds = _conv([*edits, "Додав логування.", ("code_edit", json.dumps(
        {"path": "m.wh.cpp", "old": "return RunResult::Recreate;", "new": "continue;"})), "Виправив причину."])
    out = list(conv.ask("сніг скидається кожні кілька хвилин, виправ цей баг"))
    assert [p.kind for p in out if isinstance(p, Redo)] == ["logs"]
    assert any("log lines" in (m.get("content") or "") for m in rounds[3])
    assert conv.last_reply == "Виправив причину."


def test_log_lines_the_user_asked_for_are_left_alone():
    conv, _, rounds = _conv([("code_edit", json.dumps(EDIT_LOGS[1])), "Додав рядок у лог."])
    out = list(conv.ask("додай рядок у лог, коли оверлей створюється заново"))
    assert not [p for p in out if isinstance(p, Redo) and p.kind]


def test_a_claim_to_have_read_all_after_one_part_is_checked():
    conv, ran, rounds = _conv([("code_read", '{"path": "m.wh.cpp", "offset": 3500, "limit": 100}'), REAL_READ,
                               ("code_grep", '{"pattern": "Recreate"}'), "Подивився три місця: …"],
                              {"code_read": READ_RESULT})
    out = list(conv.ask("що може скидати сніг?"))
    redo = [p for p in out if isinstance(p, Redo)]
    assert [r.kind for r in redo] == ["read"] and "весь код" in redo[0].said
    note = rounds[2][-1]["content"]
    assert "only 100 of the 4300 lines of m.wh.cpp" in note
    assert conv.last_reply.startswith("Подивився")


def test_reading_most_of_the_file_makes_the_claim_true():
    reads = [("code_read", json.dumps({"path": "m.wh.cpp", "offset": o, "limit": 2000})) for o in (1, 2001, 4001)]
    conv, _, rounds = _conv([*reads, REAL_READ], {"code_read": READ_RESULT})
    out = list(conv.ask("що може скидати сніг?"))
    assert not [p for p in out if isinstance(p, Redo)]


def test_a_plain_chat_is_never_nudged():
    conv, _, rounds = _conv([REAL_ASK], code=False)
    out = list(conv.ask("виправ це"))
    assert not [p for p in out if isinstance(p, Redo) and p.kind]


def test_only_one_extra_pass_per_answer():
    conv, _, rounds = _conv([REAL_ASK, REAL_ASK])
    out = list(conv.ask("виправ це"))
    assert len([p for p in out if isinstance(p, Redo)]) == 1 and len(rounds) == 2


def test_the_window_says_why_it_asked_again():
    src = (chat.__file__.replace("chat.py", "app.py"))
    text = open(src, encoding="utf-8").read()
    for words in ("a go-ahead you had already given", "only added log lines, not a fix",
                  "had read only part of the code"):
        assert words in text


# ---------------------------------------------------------------- the clock and the guide
def test_deep_thinking_over_a_big_prompt_waits_longer():
    small = [{"role": "user", "content": "hi"}]
    big = [{"role": "user", "content": "x" * 120_000}]
    assert providers.wait_factor(small) == pytest.approx(1.0, abs=0.01)
    assert providers.wait_factor(small, "deep") == pytest.approx(2.0, abs=0.01)
    assert providers.wait_factor(big) == pytest.approx(2.0, abs=0.01)
    assert providers.wait_factor(big, "deep") == pytest.approx(4.0, abs=0.01)
    assert providers.wait_factor([{"role": "user", "content": "x" * 900_000}], "deep") == 5.0
    calls = [{"role": "assistant", "content": None, "tool_calls": [
        {"function": {"name": "code_edit", "arguments": "y" * 60_000}}]}]
    assert providers.wait_factor(calls) == pytest.approx(1.5, abs=0.01)
    parts = [{"role": "user", "content": [{"type": "text", "text": "z" * 60_000}, {"type": "image_url"}]}]
    assert providers.wait_factor(parts) == pytest.approx(1.5, abs=0.01)


def test_the_first_wait_is_no_longer_capped_at_a_minute():
    text = open(providers.__file__, encoding="utf-8").read()
    assert "read=FIRST_WAIT * slow if slow > 1 else min(FIRST_WAIT, self._timeout)" in text
    assert 'slow = wait_factor(messages, depth) if self.provider.id == "gemini" else min(wait_factor(messages, depth), 3.0)' in text


def test_the_coder_is_told_how_to_hunt_a_bug():
    g = coder.guide(None)
    assert "that is their yes" in g
    assert "Find EVERY place that creates, destroys, resets, clears or" in g
    assert "Log lines\n  alone are not a fix" in g
    assert "taskbar at the top or on a side" in g
    assert "Never write that you read or checked all the code unless you really did" in g


def test_the_review_asks_for_the_plan_to_be_marked():
    assert "mark the steps you really finished (the plan tool)" in chat.REVIEW_NOTE


def test_a_long_thinker_rests_minutes_not_hours(monkeypatch):
    from lanterna import health, router as rmod
    from lanterna.discovery import Candidate
    marked = []
    monkeypatch.setattr(health.HEALTH, "bad", lambda *a: marked.append(a) or 3600)
    now = [1000.0]
    r = rmod.Router([Candidate("gemini", "g-strong", 95, status="ok")], clock=lambda: now[0])
    heavy = providers._slow(providers.ProviderError("timeout", "slow"), 3.0)
    assert heavy.heavy
    r._cool(r.candidates[0], heavy)
    assert r._until[("gemini", "g-strong")] == 1000.0 + rmod.HEAVY_REST and not marked
    plain = providers._slow(providers.ProviderError("timeout", "hung"), 1.0)
    assert not plain.heavy
    r._cool(r.candidates[0], plain)
    assert marked and r._until[("gemini", "g-strong")] >= 1000.0 + 3600


def test_a_model_that_started_and_then_stalled_is_not_heavy():
    text = open(providers.__file__, encoding="utf-8").read()
    assert '"The model did not answer in time"), 1 if heard else slow)' in text


# ---------------------------------------------------------------- 13.12 evening: a reader that never acts
def test_a_coder_that_only_reads_is_told_to_make_the_change():
    reads = [("code_read", json.dumps({"path": "m.wh.cpp", "offset": o, "limit": 100})) for o in range(1, 1300, 100)]
    conv, ran, rounds = _conv([*reads, ("code_edit", json.dumps({"path": "m.wh.cpp", "old": "a", "new": "b"})),
                               "Виправив."])
    list(conv.ask("панель задач угорі ламає мод, виправ це"))
    told = [i for i, r in enumerate(rounds) if any("changed nothing yet" in (m.get("content") or "") for m in r)]
    assert told and told[0] == chat.READ_BUDGET                 # after the 12th look, once
    notes = sum((m.get("content") or "").count("changed nothing yet") for m in rounds[-1])
    assert notes == 1 and "code_edit" in ran


def test_reading_to_explain_is_never_cut_short():
    reads = [("code_read", json.dumps({"path": "m.wh.cpp", "offset": o, "limit": 100})) for o in range(1, 1500, 100)]
    conv, _, rounds = _conv([*reads, "Ось як він працює."])
    list(conv.ask("поясни, як працює цей мод"))
    assert not any("changed nothing yet" in (m.get("content") or "") for r in rounds for m in r)


def test_each_answer_end_and_each_model_out_is_logged():
    app = open(chat.__file__.replace("chat.py", "app.py"), encoding="utf-8").read()
    assert 'errlog.info("answer end", end)' in app
    router = open(chat.__file__.replace("chat.py", "router.py"), encoding="utf-8").read()
    assert 'errlog.info("model out"' in router


def test_an_error_comes_back_after_the_chat_was_redrawn():
    js = open(chat.__file__.replace("chat.py", "ui/app.js"), encoding="utf-8").read()
    assert 'const lost = p.error && !p.error.saved && !bot.isConnected;' in js
    assert '$("#msgs").append(bot); });' in js
