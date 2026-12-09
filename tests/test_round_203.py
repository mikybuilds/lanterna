"""Round 203 (1.1.12b41): the twelfth check's findings L1–L6.

L1  CSS [hidden], querySelectorAll('[hidden]'), PyTorch [hidden, cell] are ordinary code: written
L2  a private key in service-account JSON, indented YAML or a Python string is hidden again
L3  commands with [hidden] in them run as before
L4  an old stand-in (from before a restart, or a file not read in this chat) is never filled with another value
L5  config("SECRET_KEY", cast=str, default=…) is hidden; AUTH_USER_MODEL isn't
L6  the stand-in map is read under its lock
"""
from __future__ import annotations

import threading

import pytest

from lanterna import coder

BEGIN = "-" * 5 + "BEGIN PRIVATE " + "KEY" + "-" * 5
END = BEGIN.replace("BEGIN", "END")
BODY = ["MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC" + "x" * 13, "Q" * 64, "Zm9vYmFy" * 8]


def _fresh():
    coder.key_files.__defaults__[-1].clear()
    coder._LOOSE.clear()
    coder._TOPS.clear()


def _coder(tmp_path, tid=7):
    _fresh()
    return coder.Coder(root=lambda: tmp_path.resolve(), ask=lambda k, d: "allow", mode=lambda: "full", tid=lambda: tid,
                       turn=lambda: "t1", emit=lambda e: None, home=tmp_path / "h")


@pytest.mark.parametrize("text", [
    "[hidden] { display: none !important; }\n", ".modal:not([hidden]) { display: flex; }\n",
    "document.querySelectorAll('[hidden]').forEach(e => e.removeAttribute('hidden'));\n",
    "h = torch.cat([hidden[-2], hidden[-1]], dim=1)\n", "return [hidden, cell]\n", "[hidden=\"until-found\"] {}\n",
    "tags: [hidden, draft]\n", "# [Hidden files]\n", "card = 'Card••••4242'\n",
])
def test_ordinary_hidden_words_are_written(tmp_path, text):
    c = _coder(tmp_path)
    c.write("new.txt", text)
    assert (tmp_path / "new.txt").read_text(encoding="utf-8") == text


@pytest.mark.parametrize("cmd", [
    'rg -n "hidden" src', "git commit -m 'respect the [hidden] attribute'", 'npx playwright test -g "[hidden] panels"',
    "python train.py --layers '[hidden, hidden]'", "echo '[Hidden files]' > notes.txt",
])
def test_commands_with_hidden_words_are_not_refused(cmd):
    assert not coder.judge(cmd, None)["never"]


@pytest.mark.parametrize("shape", [
    lambda: '{"type": "service_account", "private_key": "' + BEGIN + "\\n" + "\\n".join(BODY) + "\\n" + END + '\\n"}',
    lambda: "ssh_key: |\n  " + BEGIN + "\n  " + "\n  ".join(BODY) + "\n  " + END + "\n",
    lambda: 'KEY = """\n    ' + BEGIN + "\n    " + "\n    ".join(BODY) + "\n    " + END + '\n"""\n',
    lambda: BEGIN + "\n" + "\n".join(BODY) + "\n" + END + "\n",
])
def test_a_private_key_in_any_shape_is_hidden(shape):
    text = shape()
    for keep in ({}, None):
        out = coder.hide_secrets(text, None, keep)
        assert not any(b[:40] in out for b in BODY)


def test_an_old_stand_in_is_never_filled_with_another_value(tmp_path):
    (tmp_path / ".env").write_text("JWT_SECRET=dev-only-Secret-2024\nDB_PASSWORD=Kx9mQ2vL7pW1\n", encoding="utf-8")
    (tmp_path / "config.py").write_text('JWT = "dev-only-Secret-2024"\nDB = "Kx9mQ2vL7pW1"\nTTL = 1\n', encoding="utf-8")
    c = _coder(tmp_path)
    c.run('python -c "print(open(\'config.py\').read().splitlines()[1])"')   # the password gets a stand-in first
    token = c.stand["Kx9mQ2vL7pW1"]
    with pytest.raises(coder.CodeError):                # config.py not read in this chat: no value goes back
        c.edit("config.py", "TTL = 1", f'TTL = 1\nREFRESH = "{token}"')
    c.read("config.py")
    c.edit("config.py", "TTL = 1", f'TTL = 1\nDB2 = "{token}"')
    assert 'DB2 = "Kx9mQ2vL7pW1"' in (tmp_path / "config.py").read_text(encoding="utf-8")


def test_numbers_start_somewhere_else_each_time():
    first = next(coder._STAND_N)
    assert first > 100                                  # not 1: a stand-in from before a restart can't match


@pytest.mark.parametrize("line,hidden", [
    ('SECRET_KEY = config("SECRET_KEY", cast=str, default="django-insecure-q8v2lm9xc4rt7")', True),
    ('SECRET_KEY = config("SECRET_KEY", default="django-insecure-q8v2lm9xc4rt7", cast=str)', True),
    ('AUTH_USER_MODEL = env("AUTH_USER_MODEL", default="accounts.User")', False),
])
def test_settings_defaults(tmp_path, line, hidden):
    (tmp_path / "settings.py").write_text(line + "\n", encoding="utf-8")
    _fresh()
    assert bool(coder.secret_values(tmp_path.resolve())) == hidden


def test_the_map_is_read_while_another_chat_adds_to_it(tmp_path):
    c = _coder(tmp_path)
    errors, stop = [], threading.Event()

    def add():
        i = 0
        while not stop.is_set():
            coder.hide_secrets(f"token = Abc123Xyz789Def{i:06d}Ghi", None, c.stand)
            i += 1

    t = threading.Thread(target=add)
    t.start()
    try:
        for _ in range(300):
            try:
                c._unhide("x = 1", "x = 1")
            except RuntimeError as e:
                errors.append(e)
    finally:
        stop.set()
        t.join()
    assert not errors
