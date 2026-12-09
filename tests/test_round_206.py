"""Round 206 (1.1.12b44): the fifteenth check's findings O1–O4.

O1  many key headers on one line are looked at in linear time (b43 took minutes on 1 MB)
O2  a key whose first line is a closed string ("-----BEGIN …-----" then "MIIE…" pieces, a JSON array, a YAML list)
    is hidden; code that only names the first line still reads whole
O3  password = get_secret(X), decrypt(X), base64.b64decode(X), $(cat /run/secrets/x), (none) are no passwords
O4  a key behind a long log prefix, in a Docker JSON log, under cat -A, in PHP pieces is hidden
"""
from __future__ import annotations

import base64
import random
import time

import pytest

from lanterna import coder

BEGIN = "-" * 5 + "BEGIN PRIVATE " + "KEY" + "-" * 5
END = BEGIN.replace("BEGIN", "END")
_RAW = base64.b64encode(random.Random(206).randbytes(1190)).decode()
BODY = [_RAW[i:i + 64] for i in range(0, len(_RAW), 64)]
ROWS = [BEGIN] + BODY + [END]
BS = chr(92)


def _leaked(out):
    return [b for b in BODY[:-1] if b[:24] in out]


SHAPES = {
    "python pieces": "KEY = (\n" + "".join(f'    "{r}"\n' for r in ROWS) + ")\n",
    "json array": "[\n" + ",\n".join(f'  "{r}"' for r in ROWS) + "\n]\n",
    "yaml list": "key:\n" + "".join(f"  - '{r}'\n" for r in ROWS),
    "pprint": "[" + ",\n ".join(repr(r) for r in ROWS) + "]\n",
    "php pieces": "$k = " + "".join(f"'{r}' . \"{BS}n\" .\n  " for r in ROWS) + "'';\n",
    "php real breaks": "$k = '" + ROWS[0] + "' . \"\n\" .\n" + "".join(f"  '{r}' . \"\n\" .\n" for r in ROWS[1:]) + "'';\n",
    "long prefix": "".join("x" * 200 + " " + r + "\n" for r in ROWS),
    "docker log": "".join('{"log":"' + r + BS + 'n","stream":"stdout","time":"2026-12-09T10:00:00.1Z"}\n' for r in ROWS),
    "cat -A": "".join(r + "$\n" for r in ROWS),
    "quoted, cut off": "K = (\n" + "".join(f'    "{r}"\n' for r in ROWS[:6]) + ")\n",
}


@pytest.mark.parametrize("name", list(SHAPES))
def test_a_key_in_these_shapes_is_hidden(name):
    for keep in ({}, None):
        assert not _leaked(coder.hide_secrets(SHAPES[name], None, keep)), name


def test_a_short_key_between_closed_strings_is_hidden():
    short = "MC4CAQAwBQYDK2VwBCIEI" + "Hk9xQ2pLm7Zt4Rb8WcN1sVfJ"   # an ed25519 key is one line
    text = f'K = (\n    "{BEGIN}"\n    "{short}"\n    "{END}"\n)\n'
    assert short not in coder.hide_secrets(text, None, {})


@pytest.mark.parametrize("text", [
    f'HEADER = "{BEGIN}"\nSAMPLE = "VGhlIHF1aWNrIGJyb3duIGZveCBqdW1wcyBvdmVyIHRoZSBsYXp5IGRvZyEh"\n',
    f'H = "{BEGIN}"\nA = "VGhlIHF1aWNrIGJyb3duIGZveCBqdW1wcyBvdmVyIHRoZSBsYXp5IGRvZyEh"\n'
    f'B = "VGhlIHF1aWNrIGJyb3duIGZveCBqdW1wcyBvdmVyIHRoZSBsYXp5IGRvZyEh"\n',
    f'def f(t):\n    return t.startswith("{BEGIN}")\n',
])
def test_code_that_names_the_first_line_reads_whole(text):
    assert coder.hide_secrets(text, None, {}) == text


@pytest.mark.parametrize("text", [(BEGIN + " ") * 36000, (BEGIN + "Q" * 100 + " ") * 7800,
                                  (BEGIN + "\n") * 40000, (BEGIN + "\n" + ("Q" * 64 + "\n") * 3) * 5000])
def test_many_headers_stay_fast(text):
    t = time.perf_counter()
    coder.hide_secrets(text, None, {})
    assert time.perf_counter() - t < 5.0


@pytest.mark.parametrize("name,line,want", [
    ("settings.py", "password = get_secret(DB_NAME)", None),
    ("settings.py", "password = decrypt(ENCRYPTED_DB_PW)", None),
    ("settings.py", "password = base64.b64decode(ENC_PW).decode()", None),
    ("settings.py", "password = read_secret(path)", None),
    ("settings.py", "password = b64decode(ENC)", None),
    ("compose.yaml", 'command: redis-server --requirepass "$(cat /run/secrets/redis)"', None),
    ("compose.yaml", "command: sh -c 'redis-server --requirepass $(cat /run/secrets/redis)'", None),
    ("config.ini", "password = (none)", None),
    ("appsettings.json", '"Db": "Server=db;Password=Str0ngP4ss(2024);"', "Str0ngP4ss(2024)"),
    ("appsettings.json", '"Db": "Server=db;Password=(Start)Pw99;"', "(Start)Pw99"),
    ("appsettings.json", '"Db": "Server=db;Password=Pw(1)(2)x9;"', "Pw(1)(2)x9"),
    ("appsettings.json", '"Db": "Server=db;Password=Pw99)x;"', "Pw99)x"),
])
def test_calls_are_code_and_passwords_stay_passwords(tmp_path, name, line, want):
    (tmp_path / name).write_text(line + "\n", encoding="utf-8")
    coder.key_files.__defaults__[-1].clear()
    vals = [v for v, _ in coder.secret_values(tmp_path.resolve())]
    assert (want in vals) if want else vals == []


def test_shell_substitution_is_not_scrambled(tmp_path):
    (tmp_path / "compose.yaml").write_text('command: redis-server --requirepass "$(cat /run/secrets/redis)"\n',
                                           encoding="utf-8")
    coder.key_files.__defaults__[-1].clear()
    out = "VER=$(cat VERSION)\necho $VER\n"
    assert coder.hide_secrets(out, tmp_path.resolve(), {}) == out
