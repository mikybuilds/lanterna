"""Round 162: «What is this video about?» from the video's captions, without downloading it (video.captions)."""
import json
from pathlib import Path

import pytest

from lanterna import i18n, thinking, video
from lanterna.tools import GROUPS

LOCALE = Path(video.__file__).parent / "locale"

VTT = "\n".join([               # as YouTube writes automatic captions: a line of one space under each time
    "WEBVTT", "Kind: captions", "Language: en", "",
    "00:00:00.320 --> 00:00:02.990 align:start position:0%", " ",
    "hello<00:00:00.640><c> everyone</c><00:00:01.000><c> and</c>", "",
    "00:00:02.990 --> 00:00:03.000 align:start position:0%", "hello everyone and", " ", "",
    "00:00:03.000 --> 00:00:05.150 align:start position:0%", "hello everyone and",
    "welcome<00:00:03.400><c> to</c><c> the</c><c> show</c>", "",
    "00:01:05.000 --> 00:01:07.000", "today we talk about &amp; cats", "",
    "01:02:03.000 --> 01:02:05.000", "the end", ""])


def test_captions_become_words_with_a_time_every_minute():
    assert video.vtt_text(VTT) == ("[0:00] hello everyone and welcome to the show\n[1:05] today we talk about & cats\n"
                                   "[1:02:03] the end")
    srt = "1\n00:00:01,000 --> 00:00:02,000\nПривіт\n\n2\n00:00:02,500 --> 00:00:04,000\nЯк справи?\n"
    assert video.vtt_text(srt) == "[0:01] Привіт Як справи?"
    assert video.vtt_text("WEBVTT\n\nnothing here") == ""


def test_which_captions_are_read():
    auto = {"language": "en", "subtitles": {}, "automatic_captions": {"uk": [1], "en": [1], "en-orig": [1], "de": [1]}}
    assert video.pick_track(auto, "uk") == ("en-orig", True)            # what is spoken, not a machine translation
    own = {"language": "uk", "subtitles": {"en": [1], "uk": [1], "live_chat": [1]}, "automatic_captions": {"uk": [1]}}
    assert video.pick_track(own, "it") == ("uk", False)                 # the video's own ones first
    assert video.pick_track(own, "en") == ("en", False)
    assert video.pick_track({"language": "pl", "automatic_captions": {"pl": [1], "en": [1]}}, "uk") == ("pl", True)
    assert video.pick_track({"subtitles": {"live_chat": [1]}, "automatic_captions": {}}, "uk") is None


def fake_run(info, sub_text, seen):
    def run(args, timeout):
        seen.append(args)
        if "-J" in args:
            return 0, "noise\n" + json.dumps(info)
        out = Path(args[args.index("-o") + 1])
        lang = args[args.index("--sub-langs") + 1].rstrip("$").replace("\\", "")
        if sub_text is not None:
            out.with_name(f"{out.name}.{lang}.vtt").write_text(sub_text, encoding="utf-8")
        return 0, ""
    return run


def test_reading_a_videos_captions(tmp_path):
    info = {"title": "Cats", "channel": "Zoo", "duration": 3725, "language": "en",
            "automatic_captions": {"en-orig": [1], "uk": [1]}}
    seen = []
    c = video.captions("yt-dlp", "https://youtu.be/x", "uk", tmp_path / "cap", run=fake_run(info, VTT, seen))
    assert c["title"] == "Cats" and c["channel"] == "Zoo" and c["seconds"] == 3725
    assert c["lang"] == "en-orig" and c["auto"] and not c["cut"] and "welcome to the show" in c["text"]
    second = seen[1]
    assert "--skip-download" in second and "--write-auto-subs" in second and "--convert-subs" not in second
    assert second[second.index("--sub-langs") + 1] == "en\\-orig$" and second[-2:] == ["--", "https://youtu.be/x"]
    assert not list((tmp_path / "cap").iterdir())                      # nothing is left behind


def test_a_video_without_captions(tmp_path):
    with pytest.raises(video.VideoError, match="no captions"):
        video.captions("yt-dlp", "https://youtu.be/x", "uk", tmp_path, run=fake_run({"title": "x"}, None, []))
    with pytest.raises(video.VideoError, match="no captions"):
        video.captions("yt-dlp", "https://youtu.be/x", "uk", tmp_path,
                       run=fake_run({"subtitles": {"en": [1]}}, None, []))
    with pytest.raises(video.VideoError, match="Private video"):
        video.captions("yt-dlp", "https://youtu.be/x", "uk", tmp_path,
                       run=lambda a, t: (1, "ERROR: [youtube] x: Private video. Sign in"))


def test_long_captions_are_cut(tmp_path, monkeypatch):
    monkeypatch.setattr(video, "SUB_LIMIT", 40)
    c = video.captions("yt-dlp", "https://youtu.be/x", "en", tmp_path,
                       run=fake_run({"subtitles": {"en": [1]}}, VTT, []))
    assert c["cut"] and len(c["text"]) == 40 and not c["auto"]


def test_the_model_gets_the_tool_with_the_video_talk():
    from lanterna.app import Api
    src = Path(video.__file__).with_name("app.py").read_text(encoding="utf-8")
    assert 'Tool("video_about"' in src and "return [tool, read]" in src and callable(Api._video_tools)
    for q in ("про що це відео https://youtu.be/x", "перекажи відео", "summarize this video", "riassumi il video"):
        assert GROUPS["video"].search(q), q
    text = thinking.TOOL_TEXT["video_about"][0]
    assert thinking.TOOL_TEXT["video_about"][1] == "url" and i18n._T[text]["uk"] and i18n._T[text]["it"]
    for lang in ("de", "es", "fr", "pl"):
        assert "{x}" in json.loads((LOCALE / f"{lang}.json").read_text(encoding="utf-8"))[text], lang
