"""Writes src/lanterna/piper_voices.py: the Piper voices Lanterna offers to download, pinned to one revision of
rhasspy/piper-voices on Hugging Face, each file with its SHA-256 and size.

    python tools/piper_catalog.py

It reads voices.json at that revision, keeps the best quality of each voice (the one Lanterna downloads by itself
for a language keeps its own), leaves out sets of more than 18 people with no names (a person in them is a number),
takes each .onnx's SHA-256 from Hugging Face's own record of the file and downloads each .onnx.json (a few KB) to
hash it. Nothing else is downloaded. A voice made for a newer Piper (its phonemes are more than one character, like
en_US-mike-medium and it_IT-serena) is left out: the Piper Lanterna uses stops at once on it.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lanterna import speech  # noqa: E402

REV = speech._VOICES_AT.rsplit("/resolve/", 1)[1].strip("/")
LANGS = ["uk", "en", "it", "de", "es", "fr", "pl", "ru"]
LEAVE_OUT = {"l2arctic"}                      # 24 people named by codes, all reading English with another accent
MAX_PEOPLE = 18
QUALITY = {"high": 3, "medium": 2, "low": 1, "x_low": 0}
# who speaks: f = a woman, m = a man, "" = not sure. For a set of people, one letter for each, in Piper's order.
GENDER = {
    "lada": "f", "mykyta": "m", "oleksa": "m", "tetiana": "f",
    "alan": "m", "alba": "f", "cori": "f", "jenny_dioco": "f", "northern_english_male": "m",
    "southern_english_female": "f", "amy": "f", "bryce": "m", "danny": "m", "hfc_female": "f", "hfc_male": "m",
    "joe": "m", "john": "m", "kathleen": "f", "kristin": "f", "lessac": "f", "ljspeech": "f",
    "norman": "m", "reza_ibrahim": "m", "ryan": "m",
    "paola": "f", "riccardo": "m",
    "eva_k": "f", "karlsson": "m", "kerstin": "f", "pavoque": "m", "ramona": "f", "thorsten": "m",
    "daniela": "f", "carlfm": "m", "davefx": "m", "ald": "m",
    "gilles": "m", "siwis": "f", "tom": "m",
    "bass": "m", "darkman": "m", "gosia": "f",
    "denis": "m", "dmitri": "m", "irina": "f", "ruslan": "m",
    # sets of people
    "ukrainian_tts": {"lada": "f", "mykyta": "m", "tetiana": "f"},
    "semaine": {"prudence": "f", "spike": "m", "obadiah": "m", "poppy": "f"},
    "upmc": {"jessica": "f", "pierre": "m"},
    "sharvard": {"M": "m", "F": "f"},
    "thorsten_emotional": "m",
    "arctic": {"awb": "m", "rms": "m", "slt": "f", "ksp": "m", "clb": "f", "lnh": "f", "aew": "m", "bdl": "m",
               "jmk": "m", "rxr": "m", "fem": "m", "ljm": "f", "slp": "f", "aup": "m", "ahw": "m", "axb": "f",
               "eey": "f", "gka": "m"},
}


def main() -> int:
    c = httpx.Client(timeout=60, follow_redirects=True, headers={"User-Agent": "Lanterna voice catalog"})
    base = f"https://huggingface.co/rhasspy/piper-voices/resolve/{REV}/"
    every = c.get(base + "voices.json").raise_for_status().json()
    own = {p.rsplit("/", 1)[1]: p for p, *_ in speech.VOICES.values()}       # the voices Lanterna gets by itself
    best: dict = {}
    for key, v in every.items():
        lang = v["language"]["family"]
        if lang not in LANGS or v["name"] in LEAVE_OUT or v["num_speakers"] > MAX_PEOPLE:
            continue
        k = (v["language"]["code"], v["name"])
        old = best.get(k)
        if key in own or old is None or (old["key"] not in own and QUALITY[v["quality"]] > QUALITY[old["quality"]]):
            best[k] = v
    rows = []
    for (code, name), v in sorted(best.items(), key=lambda kv: (LANGS.index(kv[1]["language"]["family"]), kv[0])):
        onnx = next(p for p in v["files"] if p.endswith(".onnx"))
        folder = onnx.rsplit("/", 1)[0]
        info = {e["path"]: e for e in c.get(f"https://huggingface.co/api/models/rhasspy/piper-voices/tree/{REV}/{folder}")
                .raise_for_status().json()}
        lfs = info[onnx]["lfs"]
        raw = c.get(base + onnx + ".json").raise_for_status().content
        conf = json.loads(raw)
        if any(len(ph) > 1 for ph in conf.get("phoneme_id_map", {})):
            print(v["key"], "needs a newer Piper: left out")
            continue
        ids = conf.get("speaker_id_map") or {}
        people = tuple(sorted(ids, key=lambda s: ids[s])) if len(ids) > 1 else ()
        g = GENDER.get(name, "")
        genders = "".join((g.get(p, "") or "-") if isinstance(g, dict) else (g or "-") for p in people) if people else g
        rows.append((v["key"], v["language"]["family"], v["language"]["region"], name, v["quality"],
                     lfs["oid"], lfs["size"], hashlib.sha256(raw).hexdigest(), len(raw), people, genders))
        print(v["key"], len(people) or 1)
    out = ROOT / "src" / "lanterna" / "piper_voices.py"
    lines = [f'"""The Piper voices Lanterna offers to download (Settings → Reading aloud → More voices).',
             "",
             f"Made by tools/piper_catalog.py from rhasspy/piper-voices at revision {REV}: don't edit by hand.",
             "Each row: key, language, region, name, quality, .onnx SHA-256, .onnx size, .onnx.json SHA-256,",
             ".onnx.json size, the people in it (a set of more than one), who speaks (f, m, - not sure; one letter",
             'for each person of a set)."""', "", "VOICES = ("]
    lines += [f"    {r!r}," for r in rows]
    lines += [")", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    print(len(rows), "voices,", sum(max(1, len(r[9])) for r in rows), "people")
    return 0


if __name__ == "__main__":
    sys.exit(main())
