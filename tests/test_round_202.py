"""Round 202 (1.1.12b40): the eleventh check's findings K1–K10.

K1  •••• in ordinary UI text (a password field, a masked card) is written; only Lanterna's own masks are refused
K2  a password with a comma in a connection string is hidden whole
K3  git add -p / -i / -n add no new files: no refusal
K4  only a secret setting's default is hidden (not CACHE_KEY_PREFIX, TOKEN_EXPIRY, a publishable key)
K5  a changed stand-in is refused in files; a stand-in in a command is refused with a way out
K6  the refusal says to read the file again
K7  code that names a key's first and last line is no key
K8  stand-in numbers never repeat; the map has a limit
K9  git add -A asks git for the top folder once a minute
K10 git speaks English to Lanterna; a submodule is found by its entries
"""
from __future__ import annotations

import shutil
import subprocess

import pytest

from lanterna import coder

needs_git = pytest.mark.skipif(not shutil.which("git"), reason="needs git")
BEGIN = "-" * 5 + "BEGIN OPENSSH " + "PRIVATE KEY" + "-" * 5
END = BEGIN.replace("BEGIN", "END")


def _fresh():
    coder.key_files.__defaults__[-1].clear()
    coder._LOOSE.clear()
    coder._TOPS.clear()


def _coder(tmp_path):
    _fresh()
    return coder.Coder(root=lambda: tmp_path.resolve(), ask=lambda k, d: "allow", mode=lambda: "full", tid=lambda: 7,
                       turn=lambda: "t1", emit=lambda e: None, home=tmp_path / "h")


@pytest.mark.parametrize("text", [
    '<input type="password" placeholder="••••••••" />\n',
    "const masked = `•••• •••• •••• ${last4}`;\n",
    '{"pin": "PIN: ••••"}\n',
])
def test_ordinary_dots_are_written(tmp_path, text):
    c = _coder(tmp_path)
    c.write("new.txt", text)
    assert (tmp_path / "new.txt").read_text(encoding="utf-8") == text


@pytest.mark.parametrize("text", [
    'k = "AIza••••"\n', "k = '[private key ••••]'\n", "k = '[hidden 1]'\n", "k = '[Hidden 3: a value from .env]'\n",
    "k = '[hidden 1: a key ]'\n",
])
def test_lanternas_own_masks_are_refused(tmp_path, text):
    c = _coder(tmp_path)
    with pytest.raises(coder.CodeError) as e:
        c.write("new.py", text)
    assert "read it again" in str(e.value)


def test_a_file_that_already_has_a_stand_in_can_be_changed(tmp_path):
    (tmp_path / "t.py").write_text('S = "[hidden 9: a value from .env]"\nX = 1\n', encoding="utf-8")
    c = _coder(tmp_path)
    c.read("t.py")
    c.edit("t.py", "X = 1", "X = 2")
    assert "X = 2" in (tmp_path / "t.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("pw", ["Pa,ssw0rd!42", "Secret,2024!x", "MyP@ss,word99"])
def test_a_password_with_a_comma(tmp_path, pw):
    (tmp_path / "appsettings.json").write_text(
        '{"ConnectionStrings": {"Db": "Server=db;User Id=sa;Password=' + pw + ';"}}', encoding="utf-8")
    _fresh()
    out = coder.hide_secrets(f"Login failed for Password={pw} at db", tmp_path.resolve())
    assert pw not in out and pw.split(",")[1] not in out


def test_redis_password_still_stops_at_the_next_pair(tmp_path):
    (tmp_path / "appsettings.json").write_text(
        '{"Redis": "shop.redis.cache.windows.net:6380,password=R3disAzurePw99,ssl=True"}', encoding="utf-8")
    _fresh()
    assert coder.hide_secrets("pw R3disAzurePw99 ssl=True", tmp_path.resolve()) == \
        "pw [hidden: a value from appsettings.json] ssl=True"


@pytest.mark.parametrize("ws,scope", [
    ("git add -p", ""), ("git add --patch", ""), ("git add -i", ""), ("git add -v", ""), ("git add -n .", ""),
    ("git add --dry-run -A", ""), ("git add -A", "repo"), ("git add --all", "repo"), ("git add .", "folder"),
    ("git --no-pager add .", "folder"), ("git -c core.autocrlf=false add -A", "repo"),
])
def test_git_add_forms(ws, scope):
    assert coder._git_add_scope(ws.split()) == scope


def test_only_secret_settings_defaults_are_hidden(tmp_path):
    (tmp_path / "settings.py").write_text(
        'SECRET_KEY = env("SECRET_KEY", default="django-insecure-q8v2lm9xc4rt7")\n'
        'CACHE_KEY_PREFIX = env("CACHE_KEY_PREFIX", default="shop-cache-prefix")\n'
        'API_KEY_HEADER = env("API_KEY_HEADER", default="X-Api-Key-Header")\n'
        'TOKEN_EXPIRY = env("TOKEN_EXPIRY", default="1 days 00:00:00")\n'
        'STRIPE_PUBLISHABLE_KEY = env("STRIPE_PUBLISHABLE_KEY", default="pk_test_51Abcdefgh")\n', encoding="utf-8")
    _fresh()
    vals = [v for v, _ in coder.secret_values(tmp_path.resolve())]
    assert vals == ["django-insecure-q8v2lm9xc4rt7"]


def test_a_stand_in_in_a_command_is_refused_with_a_way_out():
    j = coder.judge('echo "[hidden 2: a value from .env]" >> app/config.py', None)
    assert "environment variable" in j["never"] and j.get("retry")


def test_code_naming_a_keys_lines_is_no_key():
    code = f'_SK_START = b"{BEGIN}"\n_SK_END = b"{END}"\n\n\ndef is_key(t):\n    return t.startswith(_SK_START)\n'
    assert coder.hide_secrets(code, None, {}) == code
    body = "\n".join("Q" * 60 for _ in range(3))
    assert "QQQQ" not in coder.hide_secrets(f"{BEGIN}\n{body}\n{END}\n", None, {})


def test_stand_in_numbers_never_repeat_and_the_map_has_a_limit(monkeypatch):
    monkeypatch.setattr(coder, "STAND_MAX", 3)
    keep: dict[str, str] = {}
    tokens = []
    for i in range(6):
        tokens.append(coder.hide_secrets(f"token = Abc123Xyz789Def45{i}Ghi", None, keep))
    assert len(set(tokens)) == 6 and len(keep) == 3


@needs_git
def test_git_add_all_asks_for_the_top_folder_once(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "app").mkdir()
    (tmp_path / ".env").write_text("K=1\n", encoding="utf-8")
    _fresh()
    app = (tmp_path / "app").resolve()
    assert ".env" in coder.judge("git add -A", app)["never"]
    calls = []
    real = subprocess.run
    monkeypatch.setattr(coder.subprocess, "run", lambda a, *k, **kw: (calls.append(a), real(a, *k, **kw))[1])
    coder._LOOSE.clear()
    coder.judge("git add -A", app)
    assert not any("rev-parse" in a for a in calls)
    assert coder._GIT_ENV["LC_ALL"] == "C"
