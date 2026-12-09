"""Round 205 (1.1.12b43): the fourteenth check's findings N1–N6.

N1  a private key in grep output, cat -n, a diff, log lines, a repr list or string pieces is hidden (b42 sent it)
N2  a token after a key (or after code that names a key's first line) is still found
N3  key detection takes linear time, however the lines after BEGIN look
N4  a big output with many finds is hidden in linear time
N5  requirepass followed by many spaces takes no time
N6  a password with ( ) in it is hidden; Field("password"), getpass(), os.environ.get(…) are code
"""
from __future__ import annotations

import time

import pytest

from lanterna import coder, sensitive

BEGIN = "-" * 5 + "BEGIN PRIVATE " + "KEY" + "-" * 5
END = BEGIN.replace("BEGIN", "END")
BODY = ["MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC" + "x7Kq9LmN2pR4sT", "Q" * 30 + "w8E2" + "Z" * 30,
        "Zm9vYmFy" * 8, "aGVsbG8gd29ybGQ="]
GH = "ghp_" + "Ab1Cd2Ef3Gh4Ij5Kl6Mn7Op8Qr9St0UvWxYz"


def _lines(prefix=lambda i: ""):
    rows = [BEGIN] + BODY + [END]
    return "\n".join(prefix(i) + r for i, r in enumerate(rows, 3)) + "\n"


SHAPES = {
    "grep": _lines(lambda i: f"deploy/tls.yaml:{i}:    "),
    "grep context": _lines(lambda i: f"tests/conftest.py-{i}-"),
    "cat -n": _lines(lambda i: f"{i:6d}\t"),
    "diff": _lines(lambda i: "-"),
    "log": _lines(lambda i: f"2026-12-09T10:00:{i:02d}Z app[1]: "),
    "repr": "[" + ", ".join(repr(r) for r in [BEGIN] + BODY + [END]) + "]\n",
    "js pieces": "const KEY =\n" + "".join(f"  '{r}\\n' +\n" for r in [BEGIN] + BODY + [END]) + "  '';\n",
    "json": '{"private_key": "' + "\\n".join([BEGIN] + BODY + [END]) + '\\n"}\n',
    "no END": "key: |\n  " + "\n  ".join([BEGIN] + BODY) + "\n",
    "code then key": f'HEADER = "{BEGIN}"\n\ndef is_key(t):\n    return t.startswith(HEADER)\n\nKEY = """'
                     + "\n".join([BEGIN] + BODY) + '"""\n',
}


@pytest.mark.parametrize("name", list(SHAPES))
def test_a_key_in_any_output_is_hidden(name):
    for keep in ({}, None):
        out = coder.hide_secrets(SHAPES[name], None, keep)
        assert not any(b[:30] in out for b in BODY[:3]), (name, out)


def test_prefixes_and_line_numbers_stay():
    out = coder.hide_secrets(SHAPES["grep"], None, {})
    assert out.count("\n") == SHAPES["grep"].count("\n") and "deploy/tls.yaml:4:    [hidden " in out


@pytest.mark.parametrize("text", [
    f'HEADER = "{BEGIN}"\nGH = "{GH}"\n',
    "key: |\n  " + "\n  ".join([BEGIN] + BODY) + f"\nsrc/a.py:3:TOKEN = '{GH}'\n",
])
def test_a_token_after_a_key_is_found(text):
    for keep in ({}, None):
        assert GH not in coder.hide_secrets(text, None, keep)


@pytest.mark.parametrize("text", [
    f'def load(t):\n    if not t.startswith(b"{BEGIN}"):\n        raise ValueError\n\ndef test_wrap():\n'
    f'    assert "VGhlIHF1aWNrIGJyb3duIGZveCBqdW1wcyBvdmVyIHRoZSBsYXp5IGRvZyEh" in wrap("x")\n',
    f'def wrap(b64):\n    return "{BEGIN}\\n" + b64 + "\\n{END}\\n"\n\ndef test_wrap():\n'
    f'    assert "VGhlIHF1aWNrIGJyb3duIGZveCBqdW1wcyBvdmVyIHRoZSBsYXp5IGRvZyEh" in wrap("x")\n',
    f'String pem = "{BEGIN}\\n" + base64EncodedKeyStringFromTheEnvironmentVariable + "\\n{END}";\n',
    f"```\n{BEGIN}\nMIIEv...your key here...\n{END}\n```\n",
])
def test_ordinary_code_around_key_lines_reads_whole(text):
    assert coder.hide_secrets(text, None, {}) == text


@pytest.mark.parametrize("tail", ["DEK-Info:" * 40, "\nDEK-Info:" + " " * 64000, "\nProc-Type: DEK-Info: " * 40,
                                  "\n" * 20000, ("\n" + "Q" * 39) * 10000])
def test_key_detection_is_fast(tail):
    t = time.perf_counter()
    coder.hide_secrets(BEGIN + tail, None, {})
    assert time.perf_counter() - t < 2.0


def test_many_finds_stay_fast():
    log = "".join(f"{i} token = Abc{i:06d}Xyz789Def456Ghi password=Pw{i:06d}xyz!\n" for i in range(30000))
    t = time.perf_counter()
    out = sensitive.mask(log, sensitive.find(log))
    assert time.perf_counter() - t < 10.0 and "Abc000001Xyz" not in out


def test_requirepass_with_many_spaces(tmp_path):
    (tmp_path / "compose.yaml").write_text("command: redis-server --requirepass" + " " * 5000 + "x\n", encoding="utf-8")
    coder.key_files.__defaults__[-1].clear()
    t = time.perf_counter()
    coder.secret_values(tmp_path.resolve())
    assert time.perf_counter() - t < 1.0


@pytest.mark.parametrize("line,want", [
    ('"Db": "Server=db;User Id=sa;Password=Str0ngP4ss(2024);"', "Str0ngP4ss(2024)"),
    ('"Db": "Server=db;User Id=sa;Password=Pa55w0rd(x)"', "Pa55w0rd(x)"),
    ("command: redis-server --requirepass S3cr3tRedis(1)", "S3cr3tRedis(1)"),
    ('password = Field("password", min_length=8)', None),
    ("password=getpass()", None),
    ('password = os.environ.get("DB_PASSWORD")', None),
])
def test_passwords_with_brackets(tmp_path, line, want):
    (tmp_path / "appsettings.json").write_text(line + "\n", encoding="utf-8")
    coder.key_files.__defaults__[-1].clear()
    vals = [v for v, _ in coder.secret_values(tmp_path.resolve())]
    assert (want in vals) if want else not any("Field" in v or "getpass" in v or "environ" in v for v in vals)
