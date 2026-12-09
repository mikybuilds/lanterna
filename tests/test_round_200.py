"""Round 200 (1.1.12b38): the ninth check's findings I1–I11.

I1  git add .; git commit (PowerShell's chain) is checked too
I2  code_read / code_grep hide a settings file's passwords; a hidden stand-in is never written back
I3  settings files: only named secrets, passwords in addresses and connection strings; code and labels stay
I4  a project in a repo's subfolder gets the git add check
I5  a key file already in git doesn't block git add .
I6  short plain passwords and .env.example placeholders stay readable
I7  more kinds of data, and the local server's answer, may be downloaded and read
I8  key files with Cyrillic names are matched against .gitignore
I9  web.config secrets are hidden
I10 a script run after code came down asks
I11 one cache entry per file
"""
from __future__ import annotations

import shutil
import subprocess

import pytest

from lanterna import coder

needs_git = pytest.mark.skipif(not shutil.which("git"), reason="needs git")


def _fresh():
    coder.key_files.__defaults__[-1].clear()
    coder._LOOSE.clear()


def _verdict(cmd, root=None):
    j = coder.judge(cmd, root)
    return "never" if j["never"] else "ask" if j["always"] else "ok"


def _git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


@needs_git
@pytest.mark.parametrize("cmd", ["git add .; git commit -m wip", "git add -A; git commit -m x", "git add ./",
                                 "git add .&& git commit -m x", "git add --all"])
def test_every_form_of_git_add_all_is_checked(tmp_path, cmd):
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / ".env").write_text("K=1\n", encoding="utf-8")
    _fresh()
    assert ".env" in coder.judge(cmd, tmp_path.resolve())["never"]


@needs_git
def test_a_project_in_a_subfolder_and_files_already_in_git(tmp_path):
    _git("init", "-q", cwd=tmp_path)
    _git("config", "user.email", "t" + chr(64) + "example.org", cwd=tmp_path)
    _git("config", "user.name", "t", cwd=tmp_path)
    back = tmp_path / "backend"
    back.mkdir()
    (back / ".env").write_text("K=1\n", encoding="utf-8")
    _fresh()
    assert ".env" in coder.judge("git add .", back.resolve())["never"]           # I4
    (tmp_path / ".npmrc").write_text("auto-install-peers=true\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("backend/.env\n", encoding="utf-8")
    _git("add", ".npmrc", ".gitignore", cwd=tmp_path)
    _git("commit", "-q", "-m", "x", cwd=tmp_path)
    _fresh()
    assert _verdict("git add .", tmp_path.resolve()) == "ok"                    # I5: .npmrc is in git already


@needs_git
def test_cyrillic_key_files_are_matched_against_gitignore(tmp_path):
    _git("init", "-q", cwd=tmp_path)
    (tmp_path / "бекенд").mkdir()
    (tmp_path / "бекенд" / ".env").write_text("K=1\n", encoding="utf-8")
    (tmp_path / "ключ.pem").write_text("x\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("бекенд/.env\nключ.pem\n", encoding="utf-8")
    _fresh()
    assert _verdict("git add .", tmp_path.resolve()) == "ok"


def test_settings_files_hide_only_their_secrets(tmp_path):
    (tmp_path / "settings.py").write_text(
        "EMAIL_HOST_PASSWORD = os.getenv('EMAIL_HOST_PASSWORD')\nDB_PASSWORD = env('DB_PASSWORD')\n"
        "MIDDLEWARE = [\n    'django.middleware.security.SecurityMiddleware',\n]\nSECRET_KEY = 'dj4ng0-Pr0d-S3cret-Key-xyz'\n",
        encoding="utf-8")
    (tmp_path / "application.properties").write_text(
        "spring.datasource.url=jdbc:postgresql://localhost:5432/shop\napi.title=Shop API\n"
        "server.ssl.key-store=classpath:keystore.p12\nserver.ssl.key-store-password=changeit\n", encoding="utf-8")
    (tmp_path / "appsettings.json").write_text('{"ApiVersion": "2024-06-01", "SessionTimeout": "00:20:00",\n'
                                               ' "Default": "Server=db;Database=shop;Trusted_Connection=True;"}',
                                               encoding="utf-8")
    (tmp_path / "compose.yaml").write_text("services:\n  db:\n    image: postgres:16-alpine\n", encoding="utf-8")
    (tmp_path / "web.config").write_text('<add key="StripeApiKey" value="Xq7Lm2Pz9Rt4Vb8Nc1Kd"/>\n'
                                         '<add key="SmtpPassword" value="Sm7pPw!x"/>\n', encoding="utf-8")
    _fresh()
    text = ("os.getenv( env( 'django.middleware.security.SecurityMiddleware', jdbc:postgresql://localhost:5432/shop "
            "Shop API classpath:keystore.p12 changeit 2024-06-01 00:20:00 Server=db;Database=shop; postgres:16-alpine")
    assert coder.hide_secrets(text, tmp_path.resolve()) == text
    out = coder.hide_secrets("dj4ng0-Pr0d-S3cret-Key-xyz Xq7Lm2Pz9Rt4Vb8Nc1Kd Sm7pPw!x", tmp_path.resolve())
    assert "dj4ng0" not in out and "Xq7Lm2" not in out and "Sm7pPw" not in out


def test_short_plain_passwords_and_placeholders_stay_readable(tmp_path):
    (tmp_path / ".env").write_text("DB_PASSWORD=shop\nREDIS_PASSWORD=pass\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("API_KEY=TODO\nADMIN_PASSWORD=pass\nSESSION_SECRET=keyboard cat\n"
                                           "OPENAI_API_KEY=your-api-key-here\n", encoding="utf-8")
    _fresh()
    text = "mysql -u shop shop < seed.sql; def f():\n    pass\n# TODO keyboard cat your-api-key-here"
    assert coder.hide_secrets(text, tmp_path.resolve()) == text


def test_gmail_app_passwords_with_spaces_are_hidden(tmp_path):
    (tmp_path / ".env").write_text("EMAIL_HOST_PASSWORD=abcd efgh ijkl mnop\n", encoding="utf-8")
    _fresh()
    assert "abcd efgh" not in coder.hide_secrets("pw abcd efgh ijkl mnop", tmp_path.resolve())


def test_code_read_and_grep_hide_settings_passwords_and_writes_refuse_the_stand_in(tmp_path):
    (tmp_path / "application.properties").write_text("server.port=8080\nspring.datasource.password=Sh0pDbPw!42\n",
                                                     encoding="utf-8")
    _fresh()
    c = coder.Coder(root=lambda: tmp_path.resolve(), ask=lambda k, d: "allow", mode=lambda: "full", tid=lambda: 7,
                    turn=lambda: "t1", emit=lambda e: None, home=tmp_path / "h")
    seen = c.read("application.properties")
    assert "Sh0pDbPw" not in seen and "server.port=8080" in seen
    assert "Sh0pDbPw" not in c.grep("password")
    with pytest.raises(coder.CodeError):
        c.edit("application.properties", "spring.datasource.password=[hidden: a value from application.properties]",
               "spring.datasource.password=x")
    with pytest.raises(coder.CodeError):
        c.write("application.properties", "server.port=9090\nspring.datasource.password=[hidden: a value from x]\n")
    assert "Sh0pDbPw!42" in (tmp_path / "application.properties").read_text(encoding="utf-8")


@pytest.mark.parametrize("cmd,want", [
    ("curl -L -o data.jsonl https://e.example/d.jsonl && python scripts/load.py data.jsonl", "ok"),
    ("curl -L -o public/fonts/Inter.woff2 https://e.example/i.woff2 && npm run build", "ok"),
    ("curl -s http://localhost:3000/health -o health && npm test", "ok"),
    ("curl -o model.onnx https://e.example/m.onnx && python infer.py model.onnx", "ok"),
    ("curl -o model.pkl https://e.example/m.pkl && python infer.py model.pkl", "ask"),
    ("curl -o src/utils.py https://e.example/u.py && python main.py", "ask"),
])
def test_downloads_of_data_and_of_code(cmd, want):
    assert _verdict(cmd) == want


def test_one_cache_entry_per_file(tmp_path):
    f = tmp_path / ".env"
    _fresh()
    for i in range(5):
        f.write_text(f"API_KEY=Abc123Xyz789Def{i}\n", encoding="utf-8")
        import os
        os.utime(f, (1000 + i, 1000 + i))
        coder.secret_values(tmp_path.resolve())
    assert sum(1 for k in coder._VALUES if k == str(f)) == 1
