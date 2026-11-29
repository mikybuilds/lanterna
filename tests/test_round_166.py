"""Round 166 (1.1.11b18): reading aloud with Piper when the Windows user folder has non-Latin letters («Міша»).

Piper 2023.11.14-2 on Windows stops at once (0xC0000409, nothing on stderr) when a path it gets has letters
outside ASCII, so the 🔊 button only said «Couldn't read it aloud this time». Lanterna now gives it Windows' short
(8.3) form of the folders (C:\\Users\\29F1~1\\…), but keeps the file names: Piper finds a voice's settings by
adding ".json" to the voice file's name, and the short «UK_UA-~1.ONN» has no «UK_UA-~1.ONN.json» next to it.
With no short form on that disk the window says what to do instead of a vague error.
"""
import subprocess
import sys
from pathlib import Path

import pytest

from lanterna import i18n, speech

ROOT = Path(__file__).resolve().parents[1] / "src" / "lanterna"
SHORT = {"Міша": "29F1~1"}


def fake_short(s: str) -> str:
    for long, short in SHORT.items():
        s = s.replace(long, short)
    return s if s.isascii() else ""


def test_short_path_shortens_the_folder_and_keeps_the_name():
    p = Path("C:/Users/Міша/AppData/Local/Lanterna/piper/uk_UA-ukrainian_tts-medium.onnx")
    got = speech.short_path(p, fake_short)
    assert got == str(Path("C:/Users/29F1~1/AppData/Local/Lanterna/piper/uk_UA-ukrainian_tts-medium.onnx"))
    assert got.endswith("medium.onnx") and got.isascii()


def test_short_path_leaves_latin_paths_alone_and_falls_back():
    p = Path("C:/Users/anna/piper/piper.exe")
    assert speech.short_path(p, lambda s: pytest.fail("not needed")) == str(p)
    odd = Path("C:/Users/Міша/Голос.onnx")                    # a non-Latin file name: the whole path is shortened
    assert speech.short_path(odd, lambda s: "C:\\X~1\\GOLOS~1.ONN") == "C:\\X~1\\GOLOS~1.ONN"
    assert speech.short_path(odd, lambda s: "") == str(odd)  # no short form: as it is


def _piper(tmp_path, monkeypatch, platform="win32"):
    monkeypatch.setattr(sys, "platform", platform)
    root = tmp_path / "Міша" / "piper"
    exe = root / "engine" / "piper" / ("piper.exe" if platform == "win32" else "piper")
    exe.parent.mkdir(parents=True)
    exe.write_bytes(b"exe")
    p = speech.Piper(root)
    v = p.voice_path("uk")
    v.write_bytes(b"onnx")
    v.with_suffix(".onnx.json").write_bytes(b"{}")
    return p


def test_say_gives_piper_short_folders_and_the_real_voice_name(tmp_path, monkeypatch):
    p = _piper(tmp_path, monkeypatch)
    monkeypatch.setattr(speech, "_win_short", fake_short)
    seen = {}

    def run(args, input, cwd, **kw):
        seen.update(args=args, cwd=cwd, text=input.decode("utf-8"))
        Path(args[args.index("--output_file") + 1].replace("29F1~1", "Міша")).write_bytes(b"RIFFwav")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(speech.subprocess, "run", run)
    assert p.say("Привіт!", "uk") == b"RIFFwav"
    assert all(a.isascii() for a in seen["args"]) and seen["cwd"].isascii()
    model = seen["args"][seen["args"].index("--model") + 1]
    assert model.endswith(p.voice_path("uk").name) and "29F1~1" in model
    assert seen["text"] == "Привіт!"                         # the text itself goes in as UTF-8, untouched


def test_no_short_form_says_path_and_runs_nothing(tmp_path, monkeypatch):
    p = _piper(tmp_path, monkeypatch)
    monkeypatch.setattr(speech, "_win_short", lambda s: "")
    monkeypatch.setattr(speech.subprocess, "run", lambda *a, **k: pytest.fail("Piper must not start"))
    with pytest.raises(speech.SpeechError) as e:
        p.say("Привіт!", "uk")
    assert e.value.kind == "path"


def test_linux_passes_such_paths_as_they_are(tmp_path, monkeypatch):
    p = _piper(tmp_path, monkeypatch, "linux")
    monkeypatch.setattr(speech, "_win_short", lambda s: pytest.fail("Windows only"))
    seen = {}

    def run(args, input, cwd, **kw):
        seen["args"] = args
        Path(args[args.index("--output_file") + 1]).write_bytes(b"RIFF")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(speech.subprocess, "run", run)
    assert p.say("Привіт", "uk") == b"RIFF"
    assert "Міша" in seen["args"][0]


def test_the_window_and_terminal_say_what_to_do():
    msg = "Piper can't work in a folder whose name has non-Latin letters. Choose Windows voices in Settings → Reading aloud."
    js = (ROOT / "ui" / "app.js").read_text(encoding="utf-8")
    assert f'r.error === "path" ? "{msg}"' in js
    assert f'"path": "{msg}"' in (ROOT / "tui.py").read_text(encoding="utf-8")
    for lang in ["uk", "it", "de", "es", "fr", "pl"]:
        assert i18n.t(msg, lang) != msg, lang
