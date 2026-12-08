"""Round 168 (1.1.11): many more voices for reading aloud.

Settings → Reading aloud → More voices lists every Piper voice Lanterna offers: 61 of them in 8 languages, 103
people (Ukrainian: Lada, Mykyta, Oleksa, Tetiana, and the set of Lada, Mykyta and Tetiana; 25 English voices,
Russian ones too). Each one can be heard first (Piper's own sample page), downloaded (pinned to one revision,
each file checked by SHA-256) and deleted; a new one becomes its language's voice. Every downloaded voice and
every person of a set is in the Voice list. A Russian text is read by a Russian voice when there is one.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from lanterna import gui, i18n, keys, piper_voices, speech
from lanterna.store import Store

ROOT = Path(__file__).resolve().parents[1] / "src" / "lanterna"


def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


def _have(p: speech.Piper, key: str) -> None:
    exe = p.root / "engine" / "piper" / ("piper.exe" if sys.platform == "win32" else "piper")
    exe.parent.mkdir(parents=True, exist_ok=True)
    exe.write_bytes(b"exe")
    people = speech.CATALOG[key][9]
    p.model(key).write_bytes(b"onnx")
    conf = {"speaker_id_map": {w: i for i, w in enumerate(people)}, "inference": {"length_scale": 1}}
    p.model(key).with_suffix(".onnx.json").write_text(json.dumps(conf), encoding="utf-8")


def test_the_catalog_is_pinned_and_whole():
    rows = piper_voices.VOICES
    keys_ = [r[0] for r in rows]
    assert len(rows) >= 60 and len(set(keys_)) == len(keys_)
    assert sum(max(1, len(r[9])) for r in rows) >= 100
    assert set(speech.CATALOG_LANGS) == {"uk", "en", "it", "de", "es", "fr", "pl", "ru"}
    for key, lang, region, name, quality, osha, osize, jsha, jsize, people, who in rows:
        assert re.fullmatch(r"[a-z]{2}_[A-Z]{2}-[a-z0-9_]+-(x_low|low|medium|high)", key) and key.startswith(f"{lang}_{region}-")
        assert re.fullmatch(r"[0-9a-f]{64}", osha) and re.fullmatch(r"[0-9a-f]{64}", jsha)
        assert 10_000_000 < osize < 200_000_000 and 500 < jsize < 20_000
        assert len(people) <= 18 and (len(who) == len(people) if people else who in ("", "f", "m"))
        assert speech.catalog_path(key) == f"{lang}/{key.split('-')[0]}/{name}/{quality}/{key}"
    names = {r[3] for r in rows if r[1] == "uk"}
    assert {"mykyta", "oleksa", "tetiana", "lada", "ukrainian_tts"} <= names
    for lang, (path, osha, osize, jsha, jsize) in speech.VOICES.items():     # Lanterna's own voices are in it as they are
        row = speech.CATALOG[speech.default_key(lang)]
        assert speech.catalog_path(row[0]) == path and row[5:9] == (osha, osize, jsha, jsize)


def test_labels_say_who_speaks():
    assert speech.voice_label("uk_UA-oleksa-high", "", True) == ("Олекса", "male", "")
    assert speech.voice_label("uk_UA-oleksa-high", "", False)[0] == "Oleksa"
    assert speech.voice_label("uk_UA-ukrainian_tts-medium", "tetiana", True) == ("Тетяна", "female", "")
    assert speech.voice_label("en_GB-alan-medium") == ("Alan (GB)", "male", "")
    assert speech.voice_label("en_US-arctic-medium", "slt") == ("Arctic SLT (US)", "female", "")
    assert speech.voice_label("de_DE-thorsten_emotional-medium", "whisper") == ("Thorsten", "male", "whisper")
    assert speech.voice_label("es_ES-mls_9972-low")[0] == "MLS 9972 (ES)"


def test_a_catalog_voice_is_downloaded_checked_and_removed(tmp_path, monkeypatch):
    key = "uk_UA-oleksa-high"
    onnx, conf = b"onnx" * 50, b'{"speaker_id_map": {}}'
    row = list(speech.CATALOG[key])
    row[5:9] = [hashlib.sha256(onnx).hexdigest(), len(onnx), hashlib.sha256(conf).hexdigest(), len(conf)]
    monkeypatch.setitem(speech.CATALOG, key, tuple(row))
    asked = []

    def h(req):
        asked.append(str(req.url))
        return httpx.Response(200, content=onnx if req.url.path.endswith(".onnx") else conf)

    p = speech.Piper(tmp_path / "piper")
    (p.root / "engine" / "piper").mkdir(parents=True)
    (p.root / "engine" / "piper" / ("piper.exe" if sys.platform == "win32" else "piper")).write_bytes(b"exe")
    p._download_all(key, httpx.Client(transport=httpx.MockTransport(h)))
    assert p.status("uk")["phase"] == "ready" and p.installed(key)
    assert all(u.startswith(speech._VOICES_AT + "uk/uk_UA/oleksa/high/") for u in asked)
    assert p.voices("uk") == [key] and p.choices("uk") == [key]
    assert p.remove(key) and not p.installed(key) and not p.model(key).exists()
    assert not p.remove("../../evil")
    bad = speech.Piper(tmp_path / "bad")
    bad._download_all(key, httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"x"))))
    assert bad.status("uk")["phase"] == "error" and not bad.installed(key)


def test_every_voice_and_person_is_a_choice_and_reads(tmp_path, monkeypatch):
    p = speech.Piper(tmp_path / "piper")
    for key in ("uk_UA-ukrainian_tts-medium", "uk_UA-mykyta-high", "ru_RU-irina-medium"):
        _have(p, key)
    assert p.choices("uk") == ["uk_UA-ukrainian_tts-medium#lada", "uk_UA-ukrainian_tts-medium#mykyta",
                               "uk_UA-ukrainian_tts-medium#tetiana", "uk_UA-mykyta-high"]
    assert p.pick("uk", "uk_UA-mykyta-high") == ("uk_UA-mykyta-high", "")
    assert p.pick("uk", "ru_RU-irina-medium") == ("uk_UA-ukrainian_tts-medium", "lada")   # not this language's
    assert p.pick("uk", "mykyta") == ("uk_UA-ukrainian_tts-medium", "mykyta")              # as 1.1.11b19 kept it
    assert p.pick("pl", "") == ("", "")
    seen = []

    def run(args, input, cwd, **kw):
        seen.append(args)
        Path(args[args.index("--output_file") + 1]).write_bytes(b"RIFF")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(speech.subprocess, "run", run)
    p.say("Привіт", "uk", "uk_UA-mykyta-high")
    assert seen[0][seen[0].index("--model") + 1].endswith("uk_UA-mykyta-high.onnx") and "--speaker" not in seen[0]


def test_the_window_lists_the_catalog_and_the_choices(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    _have(api._piper, "uk_UA-ukrainian_tts-medium")
    _have(api._piper, "uk_UA-mykyta-high")
    api.save_settings({"tts": "piper", "lang": "uk"})
    c = api.tts_catalog()
    assert c["langs"][0] == "uk" and len(c["voices"]) == len(speech.CATALOG)
    mine = {x["key"]: x for x in c["voices"]}
    assert mine["uk_UA-mykyta-high"]["installed"] and not mine["uk_UA-oleksa-high"]["installed"]
    assert mine["uk_UA-oleksa-high"]["name"] == "Олекса" and mine["uk_UA-oleksa-high"]["mb"] == 114
    assert mine["uk_UA-ukrainian_tts-medium"]["own"] and mine["uk_UA-ukrainian_tts-medium"]["name"] == "Лада, Микита, Тетяна"
    assert mine["de_DE-thorsten_emotional-medium"]["name"] == "Thorsten" and "пошепки" in mine["de_DE-thorsten_emotional-medium"]["people"][7]["name"]
    names = [x["name"] for x in api.tts_status()["voices"][0]["choices"]]
    assert names == ["Лада", "Микита", "Тетяна", "Микита · висока якість"]
    assert api.tts_pick("uk", "uk_UA-mykyta-high")["voices"][0]["chosen"] == "uk_UA-mykyta-high"
    got = []
    monkeypatch.setattr(api._piper, "get", lambda key, http=None: got.append(key))
    api.tts_get("uk_UA-oleksa-high")
    assert got == ["uk_UA-oleksa-high"]
    api.tts_delete("uk_UA-mykyta-high")
    assert api.tts_status()["voices"][0]["chosen"] == "uk_UA-ukrainian_tts-medium#lada"    # back to Lanterna's own


def test_a_sample_comes_from_pipers_page(monkeypatch):
    urls = []

    def h(req):
        urls.append(str(req.url))
        return httpx.Response(200, content=b"ID3mp3")

    http = httpx.Client(transport=httpx.MockTransport(h))
    assert speech.sample("uk_UA-ukrainian_tts-medium", "tetiana", http) == b"ID3mp3"
    assert urls == ["https://rhasspy.github.io/piper-samples/samples/uk/uk_UA/ukrainian_tts/medium/speaker_2.mp3"]
    for bad in ("../x", "https://evil"):
        try:
            speech.sample(bad, "", http)
            raise AssertionError("must refuse")
        except speech.SpeechError:
            pass
    big = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"0" * 2_100_000)))
    try:
        speech.sample("en_GB-alan-medium", "", big)
        raise AssertionError("too big")
    except speech.SpeechError as e:
        assert e.kind == "network"


def test_the_api_gives_the_sample(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    monkeypatch.setattr(speech, "sample", lambda key, person="", http=None: b"ID3")
    assert api.tts_sample("en_GB-alan-medium") == {"ok": True, "mp3": "SUQz"}

    def fail(*a, **k):
        raise speech.SpeechError("network")
    monkeypatch.setattr(speech, "sample", fail)
    assert api.tts_sample("en_GB-alan-medium") == {"ok": False, "error": "network"}


def test_russian_text_gets_a_russian_voice_when_there_is_one(tmp_path, monkeypatch):
    assert speech.text_lang("Привет! Это проверка голоса, всё хорошо и объяснимо.", "uk") == "ru"
    assert speech.text_lang("Привіт! Це перевірка голосу, все добре і зрозуміло.", "uk") == "uk"
    api = _api(tmp_path, monkeypatch)
    _have(api._piper, "uk_UA-ukrainian_tts-medium")
    api.save_settings({"tts": "piper", "lang": "en"})
    got = []
    monkeypatch.setattr(api._piper, "say", lambda text, lang, voice="", rate="normal": got.append(lang) or b"RIFF")
    api.tts_say("Привет! Это проверка голоса, всё хорошо и объяснимо.")
    _have(api._piper, "ru_RU-irina-medium")
    api.tts_say("Привет! Это проверка голоса, всё хорошо и объяснимо.")
    assert got == ["uk", "ru"]


def test_the_window_may_call_it_and_says_it_in_every_language():
    assert {"tts_catalog", "tts_get", "tts_delete", "tts_sample"} <= gui.METHODS
    js = (ROOT / "ui" / "app.js").read_text(encoding="utf-8")
    for call in ("api.tts_catalog(", "api.tts_get(", "api.tts_delete(", "api.tts_sample("):
        assert call in js
    assert 'id="ttsmoreget"' in (ROOT / "tui.py").read_text(encoding="utf-8")
    words = ["More voices", "Voices: {n}", "high quality", "{mb} MB", "{done} of {total} MB",
             "Downloaded", "Couldn't play the sample. Check the internet.", "{name} is ready. It reads this language now.",
             *speech.MOODS,
             "Men's and women's voices in {n} languages. Listen to one first, then download it (20–140 MB). Everything stays on this computer."]
    for w in words:
        for lang in ["uk", "it", "de", "es", "fr", "pl"]:
            assert i18n.catalog(lang).get(w), (w, lang)


def test_voices_for_a_newer_piper_are_left_out():
    """Tried on the real Piper 2023.11.14-2: it stops with 0xC0000409 on their settings (phonemes of two characters)."""
    assert not [k for k in speech.CATALOG if k.startswith(("en_US-mike-", "it_IT-serena-"))]


@pytest.mark.skipif(sys.platform not in speech.PIPER_FILES, reason="no Piper build for this system (macOS)")
def test_the_terminal_lists_the_voices_and_takes_a_new_one(tmp_path, monkeypatch):
    import asyncio

    from textual.widgets import Select

    from lanterna import tui
    api = _api(tmp_path, monkeypatch)
    _have(api._piper, "en_US-lessac-medium")
    api.save_settings({"tts": "piper", "lang": "en", "onboarded": True})

    def get(key, http=None):
        _have(api._piper, key)
        api._piper._job = {"phase": "ready", "key": key}

    monkeypatch.setattr(api._piper, "get", get)

    async def run():
        app = tui.LanternaApp(api)
        async with app.run_test(size=(110, 40)) as pilot:
            await pilot.pause()
            app.push_screen(tui.SettingsScreen())
            await pilot.pause()
            assert app.screen.query_one("#ttsmore", Select).value == "en_GB-alan-medium"
            app.screen.query_one("#ttsmoreget").press()
            for _ in range(5):
                await pilot.pause()

    asyncio.run(run())
    assert api.settings.tts_voices["piper:en"] == "en_GB-alan-medium"
