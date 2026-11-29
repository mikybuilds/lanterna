"""Round 163: reading aloud in the language of the text, not only the window's. An English answer in a Ukrainian
window is read by an English voice when there is one (speech.text_lang), and the window's voice reads the rest."""
import sys
from pathlib import Path

import pytest

from lanterna import gui, keys, speech
from lanterna.store import Store

UI = Path(gui.__file__).parent / "ui"


def _api(tmp_path, monkeypatch):
    from lanterna.app import Api
    monkeypatch.setattr(keys, "get_key", lambda n: None)
    monkeypatch.setenv("LANTERNA_HOME", str(tmp_path))
    return Api(store=Store(tmp_path / "t.db"), scheduler=False)


@pytest.mark.parametrize("text,lang", [
    ("Привіт! Ось план на тиждень: у понеділок повтори дві теми.", "uk"),
    ("Here is the plan for the week: on Monday you repeat the first two topics.", "en"),
    ("Ecco il piano della settimana: lunedì ripeti i primi due argomenti, che sono più facili.", "it"),
    ("Das ist der Plan für die Woche: am Montag wiederholst du die ersten zwei Themen.", "de"),
    ("Este es el plan de la semana: el lunes repasas los dos primeros temas, que son más fáciles.", "es"),
    ("Voici le plan de la semaine : lundi, tu révises les deux premiers thèmes, qui sont les plus faciles.", "fr"),
    ("Oto plan na tydzień: w poniedziałek powtarzasz dwa pierwsze tematy, które są łatwiejsze.", "pl"),
])
def test_the_language_of_a_text(text, lang):
    for window in ("uk", "en", "it", "pl"):
        assert speech.text_lang(text, window) == lang, (text, window)


def test_a_ukrainian_text_with_english_names_stays_ukrainian():
    # an English voice can't say Cyrillic words at all, a Ukrainian one says English names well enough
    assert speech.text_lang("Встанови Python 3.12 і VS Code", "uk") == "uk"
    assert speech.text_lang("Відкрий Settings і натисни Save, щоб зберегти зміни.", "en") == "uk"
    assert speech.text_lang("The word «привіт» means hello in Ukrainian, and it is used every day.", "uk") == "en"


def test_a_short_or_unclear_text_keeps_the_window_language():
    assert speech.text_lang("OK", "it") == "it"
    assert speech.text_lang("OK", "uk") == "en"              # Latin letters: not for the Ukrainian voice
    assert speech.text_lang("12:30", "uk") == "uk"           # no letters at all
    assert speech.text_lang("Привіт", "en") == "uk"
    assert speech.text_lang("Hello", "xx") == "en"
    assert speech.text_lang("Ciao, come stai?", "es") == "es"          # one small word is not enough
    assert speech.text_lang("Ciao, come stai? Spero che tutto sia andato bene con il lavoro.", "es") == "it"


def test_a_voice_is_there_only_with_both_of_its_files(tmp_path):
    p = speech.Piper(tmp_path / "piper")
    assert not p.has_voice("en") and not p.has_voice("xx")
    v = p.voice_path("en")
    v.parent.mkdir(parents=True, exist_ok=True)
    v.write_bytes(b"onnx")
    assert not p.has_voice("en")
    v.with_suffix(".onnx.json").write_text("{}", encoding="utf-8")
    assert p.has_voice("en") and not p.has_voice("uk")


EN = "Here is the plan for the week: on Monday you repeat the first two topics."


def test_windows_voices_read_each_text_in_its_language(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.save_settings({"tts": "system", "lang": "uk"})
    said = []
    monkeypatch.setattr(speech, "windows_voices", lambda: [("Zira", "en-US"), ("Elsa", "it-IT")])
    monkeypatch.setattr(speech, "windows_say", lambda text, lang, *more: said.append(lang) or b"RIFF")
    assert api.tts_say(EN)["ok"]
    assert api.tts_say("Ecco il piano della settimana: lunedì ripeti i primi due argomenti.")["ok"]
    assert api.tts_say("Ось план на тиждень.")["ok"]
    assert said == ["en", "it", "uk"]
    monkeypatch.setattr(speech, "windows_voices", lambda: [("Elsa", "it-IT")])
    assert api.tts_say(EN)["ok"] and said[-1] == "uk"          # no English voice here: the window's language, as before


def test_piper_reads_with_the_texts_voice_once_it_is_downloaded(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.save_settings({"tts": "piper", "lang": "uk"})
    said, have = [], {"uk"}
    monkeypatch.setattr(api._piper, "say", lambda text, lang, *more: said.append(lang) or b"RIFF")
    monkeypatch.setattr(api._piper, "has_voice", lambda lang: lang in have)
    assert api.tts_say(EN)["ok"] and said[-1] == "uk"          # the English voice isn't downloaded
    have.add("en")
    assert api.tts_say(EN)["ok"] and said[-1] == "en"
    assert api.tts_say("Ось план на тиждень.")["ok"] and said[-1] == "uk"


def test_the_terminal_reads_in_the_texts_language_too(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.save_settings({"tts": "system", "lang": "uk"})
    monkeypatch.setattr(sys, "platform", "linux")
    got = []
    monkeypatch.setattr(speech, "system_say", lambda text, lang, *more: got.append(lang))
    assert api.tts_play("Voici le plan de la semaine : lundi, tu révises les deux premiers thèmes.")["ok"]
    assert got == ["fr"]


def test_the_page_gets_the_texts_language_for_its_own_voices(tmp_path, monkeypatch):
    api = _api(tmp_path, monkeypatch)
    api.save_settings({"tts": "system", "lang": "uk"})
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(speech, "windows_voices", lambda: [])
    r = api.tts_say("Das ist der Plan für die Woche: am Montag wiederholst du die ersten zwei Themen.")
    assert r == {"ok": False, "error": "platform", "lang": "de"}
    js = (UI / "app.js").read_text(encoding="utf-8")
    assert "systemVoice(r.lang)" in js
