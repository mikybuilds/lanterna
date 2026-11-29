"""Round 167 (1.1.11b19): choose the voice and the speed for reading aloud.

Piper's Ukrainian voice holds three people (Lada, Mykyta, Tetiana) and Windows often has two voices for a language
(David and Zira for English). Settings → Reading aloud now has a Voice list for each language with more than one,
with Listen next to it, and Speed: slower, normal or faster, for every engine (Piper's length_scale, Windows' Rate,
spd-say's -r, the window's own voices). The terminal app has the same under Settings.
"""
import json
import subprocess
import sys
from pathlib import Path

from lanterna import i18n, keys, speech
from lanterna.store import Store

ROOT = Path(__file__).resolve().parents[1] / "src" / "lanterna"
UK = {"num_speakers": 3, "speaker_id_map": {"lada": 0, "mykyta": 1, "tetiana": 2},
      "inference": {"noise_scale": 0.667, "length_scale": 1.1, "noise_w": 0.8}}


def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


def _voice(p: speech.Piper, lang: str, conf: dict) -> None:
    exe = p.root / "engine" / "piper" / ("piper.exe" if sys.platform == "win32" else "piper")
    exe.parent.mkdir(parents=True, exist_ok=True)
    exe.write_bytes(b"exe")
    v = p.voice_path(lang)
    v.write_bytes(b"onnx")
    v.with_suffix(".onnx.json").write_text(json.dumps(conf), encoding="utf-8")


def _run(seen):
    def run(args, input, cwd, **kw):
        seen.append(args)
        Path(args[args.index("--output_file") + 1]).write_bytes(b"RIFF")
        return subprocess.CompletedProcess(args, 0, b"", b"")
    return run


def test_speakers_come_from_the_voice_in_its_order(tmp_path):
    p = speech.Piper(tmp_path / "piper")
    assert p.speakers("uk") == []                                  # not downloaded
    _voice(p, "uk", UK)
    _voice(p, "en", {"num_speakers": 1, "speaker_id_map": {}})
    assert p.speakers("uk") == ["lada", "mykyta", "tetiana"] and p.speakers("en") == []


def test_say_asks_piper_for_the_person_and_the_speed(tmp_path, monkeypatch):
    p = speech.Piper(tmp_path / "piper")
    _voice(p, "uk", UK)
    seen = []
    monkeypatch.setattr(speech.subprocess, "run", _run(seen))
    p.say("Привіт", "uk", "mykyta", "slow")
    p.say("Привіт", "uk", "nobody", "normal")                      # unknown: the set's first person, normal speed
    p.say("Привіт", "uk", "tetiana", "fast")
    a, b, c = seen
    assert a[a.index("--speaker") + 1] == "1" and a[a.index("--length_scale") + 1] == "1.38"   # 1.1 × 1.25
    assert b[b.index("--speaker") + 1] == "0" and "--length_scale" not in b
    assert c[c.index("--speaker") + 1] == "2" and c[c.index("--length_scale") + 1] == "0.88"


def test_settings_list_the_voices_and_keep_the_pick(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    _voice(api._piper, "uk", UK)
    api.save_settings({"tts": "piper", "lang": "uk"})
    v = api.tts_status()
    assert v["rate"] == "normal"
    assert [x["lang"] for x in v["voices"]] == ["uk"]
    row = v["voices"][0]
    own = "uk_UA-ukrainian_tts-medium"
    assert [c["name"] for c in row["choices"]] == ["Лада", "Микита", "Тетяна"] and row["chosen"] == own + "#lada"
    assert row["choices"][1]["gender"] == "male"
    assert api.tts_pick("uk", own + "#mykyta")["voices"][0]["chosen"] == own + "#mykyta"
    assert api.tts_pick("uk", "../evil")["voices"][0]["chosen"] == own + "#mykyta"    # not one of them: ignored
    assert api.tts_pick("en", own + "#tetiana")["voices"][0]["chosen"] == own + "#mykyta"
    api.settings.tts_voices = {"piper:uk": "tetiana"}               # as 1.1.11b19 kept it: still understood
    assert api.tts_status()["voices"][0]["chosen"] == own + "#tetiana"
    api.tts_pick("uk", own + "#mykyta")
    api.save_settings({"tts_rate": "fast"})
    api.save_settings({"tts_rate": "ludicrous"})                   # unknown: ignored
    assert api.settings.tts_rate == "fast"
    api.save_settings({"lang": "en"})
    assert api.tts_status()["voices"][0]["choices"][0]["name"] == "Lada"   # Latin letters in other languages


def test_reading_uses_the_pick_and_listen_says_the_sample(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    _voice(api._piper, "uk", UK)
    api.save_settings({"tts": "piper", "lang": "uk", "tts_rate": "slow"})
    api.tts_pick("uk", "uk_UA-ukrainian_tts-medium#tetiana")
    got = []
    monkeypatch.setattr(api._piper, "say", lambda text, lang, speaker="", rate="normal": got.append((text, lang, speaker, rate)) or b"RIFF")
    assert api.tts_say("Добрий день, як справи?")["ok"]
    assert api.tts_try("uk")["ok"] and api.tts_try("xx")["ok"]
    assert got[0][1:] == ("uk", "uk_UA-ukrainian_tts-medium#tetiana", "slow")
    assert got[1] == (speech.SAMPLES["uk"], "uk", "uk_UA-ukrainian_tts-medium#tetiana", "slow")
    assert got[2][0] == speech.SAMPLES["uk"]
    api.save_settings({"tts": "off"})
    assert api.tts_try("uk") == {"ok": False, "error": "off"}


def test_windows_voices_are_listed_by_their_short_names(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    rows = [("Microsoft Zira Desktop", "en-US", "female"), ("Microsoft David Desktop", "en-US", "male"),
            ("Microsoft Irina Desktop", "ru-RU", "female")]
    monkeypatch.setattr(speech, "windows_voice_rows", lambda: rows)
    monkeypatch.setattr(speech, "windows_voices", lambda: [(n, c) for n, c, _g in rows])
    api.save_settings({"tts": "system", "lang": "uk"})
    v = api.tts_status()["voices"]
    assert [x["lang"] for x in v] == ["en"]                        # Irina is the only Russian voice: nothing to choose
    assert [c["name"] for c in v[0]["choices"]] == ["Zira", "David"]
    assert api.tts_pick("en", "Microsoft David Desktop")["voices"][0]["chosen"] == "Microsoft David Desktop"
    got = []
    monkeypatch.setattr(speech, "windows_say", lambda text, lang, name="", rate="normal": got.append((lang, name, rate)) or b"RIFF")
    assert api.tts_say("This is how the answer sounds in English, with the words you know.")["ok"]
    assert got == [("en", "Microsoft David Desktop", "normal")]


def test_spd_say_gets_the_speed(monkeypatch):
    seen = []
    monkeypatch.setattr(speech.shutil, "which", lambda n: "/usr/bin/spd-say" if n == "spd-say" else None)
    monkeypatch.setattr(speech.subprocess, "Popen", lambda args, **kw: seen.append(args) or type("P", (), {"poll": lambda s: 0})())
    monkeypatch.setattr(speech.subprocess, "run", lambda *a, **k: None)
    speech.system_say("привіт", "uk", "fast")
    speech.system_say("привіт", "uk")
    assert seen[0] == ["/usr/bin/spd-say", "-w", "-l", "uk", "-r", "35", "привіт"]
    assert seen[1] == ["/usr/bin/spd-say", "-w", "-l", "uk", "привіт"]


def test_the_window_and_terminal_have_the_choices():
    js = (ROOT / "ui" / "app.js").read_text(encoding="utf-8")
    assert "api.tts_pick(" in js and "api.tts_try(" in js and 'id="tts-rate"' in js and "WEB_RATE[S.settings.tts_rate]" in js
    tui = (ROOT / "tui.py").read_text(encoding="utf-8")
    assert 'id=f"ttsvoice-{i}"' in tui and 'id=f"ttsrate-{k}"' in tui and 'id="ttstry"' in tui
    for s in ["Speed", "Slower", "Normal", "Faster", "Listen", "Voice: {lang}", "female voice", "male voice", "Voice:", "Speed:"]:
        for lang in ["uk", "it", "de", "es", "fr", "pl"]:
            assert i18n.catalog(lang).get(s), (s, lang)
    assert set(speech.SAMPLES) == set(speech.CATALOG_LANGS) and set(speech.RATES) == set(speech._SAPI_RATE) == set(speech._WEB_RATE)


def test_the_window_may_call_them():
    from lanterna import gui
    assert {"tts_pick", "tts_try", "tts_status", "tts_say"} <= gui.METHODS
