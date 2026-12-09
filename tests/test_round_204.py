"""Round 204 (1.1.12b42): the thirteenth check's findings M1–M4, and grep's hiding past GREP_MAX.

M1  a settings line with many `k = v,` arguments no longer freezes Lanterna (the regex was exponential)
M2  only a block whose body comes right after its BEGIN line is a key; one without END ends with its body
M3  a stand-in copied from code_grep goes back into that file
    code_grep's answer past GREP_MAX is hidden too
    password = Field(…) is code, not a password
"""
from __future__ import annotations

import time

import pytest

from lanterna import coder

BEGIN = "-" * 5 + "BEGIN RSA PRIVATE " + "KEY" + "-" * 5
END = BEGIN.replace("BEGIN", "END")
BODY = ["MIIEowIBAAKCAQEAvq" + "x" * 46, "Q" * 64, "Zm9vYmFy" * 8]
SHA = "9307b3b915efb5171ff14d8cb55fbcc798c6c0ef1456d66ded1a6aa723a58b7b"


def _fresh():
    coder.key_files.__defaults__[-1].clear()
    coder._LOOSE.clear()
    coder._TOPS.clear()


def _coder(tmp_path):
    _fresh()
    return coder.Coder(root=lambda: tmp_path.resolve(), ask=lambda k, d: "allow", mode=lambda: "full", tid=lambda: 7,
                       turn=lambda: "t1", emit=lambda e: None, home=tmp_path / "h")


@pytest.mark.parametrize("spaces", [1, 2])
def test_many_arguments_dont_freeze(tmp_path, spaces):
    eq = " " * spaces + "=" + " " * spaces
    args = ", ".join(f"opt{i}{eq}{i}" for i in range(60))
    (tmp_path / "settings.py").write_text(f'CACHES = {{"default": cache_config("CACHE_URL", {args})}}\n', encoding="utf-8")
    _fresh()
    t = time.perf_counter()
    coder.secret_values(tmp_path.resolve())
    assert time.perf_counter() - t < 1.0


@pytest.mark.parametrize("code", [
    f'def load(t):\n    if not t.startswith(b"{BEGIN}"):\n        raise ValueError\n\nPINNED = "{SHA}"\n'
    "def check():\n    return verify_signature_with_the_pinned_certificate_and_keys()\n",
    f'const HEAD = "{BEGIN}";\nconst SAMPLE = "{"QUJD" * 16}";\nconst FOOT = "{END}";\n',
])
def test_code_around_key_headers_reads_whole(code):
    assert coder.hide_secrets(code, None, {}) == code
    assert coder.hide_secrets(code, None) == code


@pytest.mark.parametrize("text", [
    BEGIN + "\n" + "\n".join(BODY) + "\n" + END + "\n",
    '{"private_key": "' + BEGIN + "\\n" + "\\n".join(BODY) + "\\n" + END + '\\n"}',
    "key: |\n  " + BEGIN + "\n  " + "\n  ".join(BODY) + "\n",               # no END: cut off output
    BEGIN + "\nProc-Type: 4,ENCRYPTED\nDEK-Info: AES-128-CBC,ABCDEF\n\n" + "\n".join(BODY) + "\n" + END,
])
def test_real_keys_stay_hidden(text):
    for keep in ({}, None):
        out = coder.hide_secrets(text, None, keep)
        assert not any(b[:40] in out for b in BODY)


def test_a_key_without_end_doesnt_hide_what_comes_after():
    out = coder.hide_secrets(BEGIN + "\n" + BODY[1] + "\n\nviews.py:1:def index():\n", None, {})
    assert "views.py:1:def index():" in out and BODY[1] not in out


def test_grep_then_edit_with_its_stand_in(tmp_path):
    (tmp_path / ".env").write_text("SECRET_KEY=django-insecure-q8v2lm9xc4rt7\n", encoding="utf-8")
    (tmp_path / "settings.py").write_text('SECRET_KEY = env("SECRET_KEY", default="django-insecure-q8v2lm9xc4rt7")\n',
                                          encoding="utf-8")
    c = _coder(tmp_path)
    found = c.grep("SECRET_KEY")
    line = found.split(":", 2)[2]
    assert "django-insecure" not in line and "[hidden " in line
    c.edit("settings.py", line, line.replace("env(", "env.str("))
    assert 'env.str("SECRET_KEY", default="django-insecure-q8v2lm9xc4rt7")' in \
        (tmp_path / "settings.py").read_text(encoding="utf-8")


def test_grep_past_its_limit_still_hides(tmp_path, monkeypatch):
    monkeypatch.setattr(coder, "GREP_MAX", 2)
    (tmp_path / ".env").write_text("DB_PASSWORD=Pg5ecretPw77\n", encoding="utf-8")
    (tmp_path / "a.py").write_text("\n".join(f'P{i} = "Pg5ecretPw77"' for i in range(5)) + "\n", encoding="utf-8")
    c = _coder(tmp_path)
    out = c.grep("P")
    assert "more matches" in out and "Pg5ecretPw77" not in out


def test_password_equals_a_call_is_code(tmp_path):
    (tmp_path / "settings.py").write_text('password = Field("password", min_length=8)\n', encoding="utf-8")
    _fresh()
    assert "Field" not in [v for v, _ in coder.secret_values(tmp_path.resolve())]
