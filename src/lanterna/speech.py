"""Reading answers aloud (Settings → Reading aloud). Three choices:

off     — nothing.
system  — the voices already on the computer, nothing to download: on Windows through Windows' own speech
          (System.Speech, the same voices as Narrator's "Desktop" ones); the terminal app on Linux uses spd-say.
piper   — Piper, a separate free program with natural voices (it is GPL-licensed, so it is not part of Lanterna:
          it is downloaded on request from its own release page into Lanterna's folder, as pinned files checked by
          SHA-256, and runs as its own program). Works offline after the download.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
import tarfile
from pathlib import Path
from typing import Callable

import httpx

from .mathtext import for_speech

ENGINES = ("off", "system", "piper")
MAX_CHARS = 6000
RATES = {"slow": 1.25, "normal": 1.0, "fast": 0.8}     # how fast it reads; Piper's length_scale (longer = slower)
_SAPI_RATE = {"slow": -3, "normal": 0, "fast": 3}       # Windows' voices: -10…10
_SPD_RATE = {"slow": "-35", "normal": "0", "fast": "35"}  # spd-say: -100…100
_WEB_RATE = {"slow": 0.8, "normal": 1.0, "fast": 1.25}   # the window's own voices (speechSynthesis)
SAMPLES = {      # what Listen says in Settings, in the voice's own language
    "uk": "Привіт! Ось так звучить мій голос.",
    "en": "Hello! This is how my voice sounds.",
    "it": "Ciao! Ecco come suona la mia voce.",
    "de": "Hallo! So klingt meine Stimme.",
    "es": "¡Hola! Así suena mi voz.",
    "fr": "Bonjour ! Voici comment sonne ma voix.",
    "pl": "Cześć! Tak brzmi mój głos.",
}
SPEAKERS = {     # the people in Piper's voices that hold more than one (the Ukrainian one has three)
    "lada": ("Лада", "Lada", "female"),
    "mykyta": ("Микита", "Mykyta", "male"),
    "tetiana": ("Тетяна", "Tetiana", "female"),
}

_PIPER = "https://github.com/rhasspy/piper/releases/download/2023.11.14-2/"
PIPER_FILES = {   # platform: (url, sha256, size)
    "win32": (_PIPER + "piper_windows_amd64.zip", "f3c58906402b24f3a96d92145f58acba6d86c9b5db896d207f78dc80811efcea", 22477236),
    "linux": (_PIPER + "piper_linux_x86_64.tar.gz", "a50cb45f355b7af1f6d758c1b360717877ba0a398cc8cbe6d2a7a3a26e225992", 26460462),
}
_VOICES_AT = "https://huggingface.co/rhasspy/piper-voices/resolve/e7229f7d33a10e145e109b886d661984201ac3c4/"
VOICES = {        # lang: (path without .onnx, onnx sha256, onnx size, json sha256, json size)
    "uk": ("uk/uk_UA/ukrainian_tts/medium/uk_UA-ukrainian_tts-medium",
           "7920419ac5f6fd8b6450520f24b52ed5a319cb53dd018fbcd71c9e079cbac84f", 76735663,
           "4e96e72917ca9b94edc77d6ccfee03a73f450ba2fc1ca93c2e562bc014e5aa55", 2002),
    "en": ("en/en_US/lessac/medium/en_US-lessac-medium",
           "5efe09e69902187827af646e1a6e9d269dee769f9877d17b16b1b46eeaaf019f", 63201294,
           "efe19c417bed055f2d69908248c6ba650fa135bc868b0e6abb3da181dab690a0", 4885),
    "it": ("it/it_IT/paola/medium/it_IT-paola-medium",
           "6fc918b5a0ea6137382833dddfa567bffbe6a5060c02043c87192ee59c04210c", 63511038,
           "aea19c0a7fce29fbc359b93f10e7902854401e4c95ae2ea328ae516b15d296cf", 7099),
    "de": ("de/de_DE/thorsten/medium/de_DE-thorsten-medium",
           "7e64762d8e5118bb578f2eea6207e1a35a8e0c30595010b666f983fc87bb7819", 63201294,
           "974adee790533adb273a1ac88f49027d2a1b8f0f2cf4905954a4791e79264e85", 4819),
    "es": ("es/es_ES/davefx/medium/es_ES-davefx-medium",
           "6658b03b1a6c316ee4c265a9896abc1393353c2d9e1bca7d66c2c442e222a917", 63201294,
           "0e0dda87c732f6f38771ff274a6380d9252f327dca77aa2963d5fbdf9ec54842", 4817),
    "fr": ("fr/fr_FR/siwis/medium/fr_FR-siwis-medium",
           "641d1ab097da2b81128c076810edb052b385decc8be3381814802a64a73baf99", 63201294,
           "39479916c2db192b5ac9764daddd0c744d83e023ad890c6976c0633ae4df8959", 4875),
    "pl": ("pl/pl_PL/gosia/medium/pl_PL-gosia-medium",
           "38f66464240ed74f186e6b7dc13c6e3b22e023426299f25c2b3cc9dfa9373fbc", 63201294,
           "1aefb31a9d53ffe44a8163ff73ec833acb7a6253848f6bb0403d8a66f9c7510d", 4814),
}


# ---------------------------------------------------------------- the language of the text
# The voice follows the text, not the window: an English answer in a Ukrainian window is read by an English voice.
_LANG_WORDS = {      # the small words each language uses most
    "en": set("the and is are was of to you your that it with for this have not be on what can will".split()),
    "it": set("il che di la è per non un una sono con della del le gli si anche più come questo".split()),
    "de": set("der die und das ist nicht mit ein eine ich sie zu auf für den dem es auch wie sich".split()),
    "es": set("el la que de y en los es por una con para las del se más pero como esto".split()),
    "fr": set("le la les et est des une pour que pas dans vous ce il je sur qui au du avec".split()),
    "pl": set("i w nie się to na jest że z do jak co ale tak po od czy już".split()),
}
_LANG_MARKS = {"de": "äöüß", "es": "ñ¿¡", "fr": "çœêâîôûëï", "it": "ìò", "pl": "ąęłśżźćń"}     # letters of one language
_WORD = re.compile(r"[^\W\d_]+")


def text_lang(text: str, fallback: str) -> str:
    """The language a text is written in, among the voices Lanterna has (VOICES). A text with a good part of
    Cyrillic letters is Ukrainian (an English voice can't say Cyrillic words at all, a Ukrainian one says English
    names well enough); one in Latin letters is the language whose small words and own letters it has most. A
    short or unclear text keeps the fallback (the window's language), or English when the window is Ukrainian."""
    fallback = fallback if fallback in VOICES else "en"
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return fallback
    if sum("Ѐ" <= c <= "ӿ" for c in letters) * 10 >= len(letters) * 3:          # 30% or more
        return "uk"
    latin = fallback if fallback != "uk" else "en"
    low = text.lower()
    words = _WORD.findall(low)
    score = {lang: sum(w in small for w in words) for lang, small in _LANG_WORDS.items()}
    for lang, marks in _LANG_MARKS.items():
        score[lang] += 2 * sum(low.count(m) for m in marks)
    best = max(score, key=lambda k: score[k])
    return best if score[best] >= 2 and score[best] > score[latin] else latin


def short_path(path: Path, short: Callable[[str], str] | None = None) -> str:
    """Windows: the path in its short (8.3) form when it has letters outside ASCII, like a user folder «Міша»
    (C:\\Users\\29F1~1\\…): programs such as Piper can't open the long one. Elsewhere, or with no short form
    (turned off on that disk), the path as it is. Only the folder is shortened: Piper finds a voice's
    settings by adding ".json" to the voice file's name, so «…medium.onnx» must keep its long name."""
    s = str(path)
    if s.isascii() or (sys.platform != "win32" and short is None):
        return s
    if not path.name.isascii():
        return (short or _win_short)(s) or s
    folder = (short or _win_short)(str(path.parent)) or str(path.parent)
    return str(Path(folder) / path.name)


def _win_short(s: str) -> str:
    import ctypes
    buf = ctypes.create_unicode_buffer(32768)
    n = ctypes.windll.kernel32.GetShortPathNameW(s, buf, len(buf))
    return buf.value if 0 < n < len(buf) else ""


class SpeechError(Exception):
    """kind: platform | not_ready | engine | network | cancelled | no_player | path"""

    def __init__(self, kind: str, message: str = ""):
        super().__init__(message or kind)
        self.kind = kind


def speakable(text: str) -> str:
    """The answer as plain sentences to read: no code blocks, links, tables or markdown signs; formulas as text."""
    t = re.sub(r"```.*?```", " ", for_speech(text or ""), flags=re.S)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"^\s*\|?[-:| ]{3,}\|?\s*$", " ", t, flags=re.M)        # table rules
    t = t.replace("|", ", ")
    t = re.sub(r"^\s{0,3}(#{1,6}|>|[-*+•]|\d+[.)])\s+", "", t, flags=re.M)
    t = re.sub(r"[*_~#$]+", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{2,}", "\n", t).strip()
    return t[:MAX_CHARS]


# ---------------------------------------------------------------- Piper, a separate program in Lanterna's folder
class Piper:
    def __init__(self, root: Path):
        self.root = root
        self._lock = threading.Lock()
        self._job: dict = {}
        self._cancel = threading.Event()

    def binary(self) -> Path | None:
        name = "piper.exe" if sys.platform == "win32" else "piper"
        eng = self.root / "engine"
        for p in sorted(eng.rglob(name)) if eng.is_dir() else []:
            if p.is_file():
                return p
        return None

    def voice_path(self, lang: str) -> Path:
        return self.root / (VOICES.get(lang, VOICES["en"])[0].rsplit("/", 1)[1] + ".onnx")

    def _config(self, lang: str) -> dict:
        import json
        try:
            return json.loads(self.voice_path(lang).with_suffix(".onnx.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def speakers(self, lang: str) -> list[str]:
        """The people this language's voice can speak as, in its own order ([] when it is one person or missing)."""
        ids = self._config(lang).get("speaker_id_map") or {}
        names = sorted((n for n in ids if isinstance(ids[n], int)), key=lambda n: ids[n]) if isinstance(ids, dict) else []
        return names if len(names) > 1 else []

    def has_voice(self, lang: str) -> bool:
        """The voice for this language is downloaded (both of its files)."""
        v = self.voice_path(lang)
        return lang in VOICES and v.is_file() and v.with_suffix(".onnx.json").is_file()

    def status(self, lang: str) -> dict:
        with self._lock:
            job = dict(self._job)
        v = VOICES.get(lang, VOICES["en"])
        engine_mb = round(PIPER_FILES.get(sys.platform, ("", "", 0))[2] / 1e6)
        return {"engine": self.binary() is not None, "voice": self.voice_path(lang).is_file()
                and self.voice_path(lang).with_suffix(".onnx.json").is_file(),
                "platform_ok": sys.platform in PIPER_FILES, "engine_mb": engine_mb, "voice_mb": round(v[2] / 1e6),
                "phase": job.get("phase", "idle"), "done": job.get("done", 0), "total": job.get("total", 0),
                "error": job.get("error", "")}

    def setup(self, lang: str, http: httpx.Client | None = None) -> dict:
        with self._lock:
            if self._job.get("phase") == "downloading":
                return self.status(lang)
            self._job = {"phase": "downloading", "done": 0, "total": 0, "error": ""}
        self._cancel.clear()
        threading.Thread(target=self._download_all, args=(lang, http), daemon=True).start()
        return self.status(lang)

    def cancel(self) -> None:
        self._cancel.set()

    def _set(self, **kw) -> None:
        with self._lock:
            self._job.update(kw)

    def _download_all(self, lang: str, http: httpx.Client | None) -> None:
        from .voice import _safe_extract
        lang = lang if lang in VOICES else "en"
        path, osha, osize, jsha, jsize = VOICES[lang]
        todo = []
        if self.binary() is None:
            if sys.platform not in PIPER_FILES:
                self._set(phase="error", error="platform")
                return
            todo.append(("engine", *PIPER_FILES[sys.platform]))
        if not self.voice_path(lang).is_file():
            todo.append(("voice", _VOICES_AT + path + ".onnx", osha, osize))
        if not self.voice_path(lang).with_suffix(".onnx.json").is_file():
            todo.append(("config", _VOICES_AT + path + ".onnx.json", jsha, jsize))
        self._set(total=sum(x[3] for x in todo))
        client = http or httpx.Client(timeout=httpx.Timeout(30, read=120), follow_redirects=True,
                                      headers={"User-Agent": "Lanterna"})
        try:
            self.root.mkdir(parents=True, exist_ok=True)
            for kind, url, sha, _size in todo:
                part = self.root / (url.rsplit("/", 1)[1] + ".part")
                self._fetch(client, url, sha, part)
                done = part.with_name(part.name[:-5])
                part.replace(done)
                if kind == "engine":
                    shutil.rmtree(self.root / "engine", ignore_errors=True)
                    _safe_extract(done, self.root / "engine")
                    done.unlink(missing_ok=True)
            self._set(phase="ready")
        except SpeechError as e:
            self._set(phase="error" if e.kind != "cancelled" else "idle", error=e.kind)
        except (OSError, httpx.HTTPError, zipfile.BadZipFile, tarfile.TarError) as e:
            self._set(phase="error", error=str(e)[:200])
        finally:
            if http is None:
                client.close()

    def _fetch(self, client: httpx.Client, url: str, sha: str, part: Path) -> None:
        h = hashlib.sha256()
        with client.stream("GET", url) as r:
            if r.status_code != 200:
                raise SpeechError("network", f"{r.status_code} for {url}")
            with open(part, "wb") as out:
                for chunk in r.iter_bytes(1 << 16):
                    if self._cancel.is_set():
                        out.close()
                        part.unlink(missing_ok=True)
                        raise SpeechError("cancelled")
                    out.write(chunk)
                    h.update(chunk)
                    with self._lock:
                        self._job["done"] = self._job.get("done", 0) + len(chunk)
        if h.hexdigest() != sha:
            part.unlink(missing_ok=True)
            raise SpeechError("network", "the downloaded file is not the expected one")

    def say(self, text: str, lang: str, speaker: str = "", rate: str = "normal") -> bytes:
        """The text as WAV bytes; speaker: one of speakers(lang) (else the voice's first), rate: one of RATES."""
        exe, model = self.binary(), self.voice_path(lang)
        if exe is None or not model.is_file():
            raise SpeechError("not_ready", "Piper or its voice is not downloaded yet")
        fd, out = tempfile.mkstemp(suffix=".wav", prefix="lanterna-say-")
        import os
        os.close(fd)
        try:
            # Piper can't open a path with letters outside ASCII (a Windows user named «Міша»): it stops at once
            # with 0xC0000409 and says nothing. Windows' short form of the same paths has none.
            args = [short_path(exe), "--model", short_path(model), "--output_file", short_path(Path(out))]
            conf = self._config(lang)
            ids = conf.get("speaker_id_map") or {}
            if speaker and isinstance(ids, dict) and isinstance(ids.get(speaker), int):
                args += ["--speaker", str(ids[speaker])]
            if RATES.get(rate, 1.0) != 1.0:
                base = (conf.get("inference") or {}).get("length_scale", 1.0)
                base = base if isinstance(base, (int, float)) and 0.3 <= base <= 3 else 1.0
                args += ["--length_scale", f"{base * RATES[rate]:.2f}"]
            where = short_path(exe.parent)
            if sys.platform == "win32" and not all(a.isascii() for a in [*args, where]):
                raise SpeechError("path", "Piper can't open a folder whose name has letters outside ASCII, and "
                                  "Windows has no short name for it")
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            r = subprocess.run(args, input=text.encode("utf-8"),
                               capture_output=True, timeout=300, creationflags=flags, cwd=where)
            if r.returncode != 0:
                raise SpeechError("engine", r.stderr.decode("utf-8", "replace")[-300:])
            return Path(out).read_bytes()
        except subprocess.TimeoutExpired as e:
            raise SpeechError("engine", "Piper took too long") from e
        finally:
            Path(out).unlink(missing_ok=True)


# ---------------------------------------------------------------- Windows' own voices
_SAPI = "System.Speech, Version=4.0.0.0, Culture=neutral, PublicKeyToken=31bf3856ad364e35"
_sapi_lock = threading.Lock()


def windows_voices() -> list[tuple[str, str]]:
    """[(voice name, culture like "en-US")] of the voices Windows has, [] when there is no Windows speech."""
    return [(n, c) for n, c, _g in windows_voice_rows()]


def windows_voice_rows() -> list[tuple[str, str, str]]:
    """[(voice name, culture, "female" | "male" | "")] of the voices Windows has."""
    if sys.platform != "win32":
        return []
    try:
        import clr                                         # pythonnet: it is already there for the window
        clr.AddReference(_SAPI)
        from System.Speech.Synthesis import SpeechSynthesizer
    except Exception:                                      # noqa: BLE001  no .NET speech on this PC
        return []
    with _sapi_lock:
        s = SpeechSynthesizer()
        try:
            return [(v.VoiceInfo.Name, v.VoiceInfo.Culture.Name,
                     {"Female": "female", "Male": "male"}.get(str(v.VoiceInfo.Gender), ""))
                    for v in s.GetInstalledVoices() if v.Enabled]
        finally:
            s.Dispose()


def has_windows_voice(lang: str) -> bool:
    return any(c.lower().startswith(lang.lower()) for _n, c in windows_voices())


def windows_say(text: str, lang: str, name: str = "", rate: str = "normal") -> bytes:
    """The text as WAV bytes in a Windows voice for this language: the one named, if it is one of them, else the first."""
    mine = [n for n, c in windows_voices() if c.lower().startswith(lang.lower())]
    voice = name if name in mine else next(iter(mine), None)
    if voice is None:
        raise SpeechError("no_voice" if sys.platform == "win32" else "platform")
    import clr
    clr.AddReference(_SAPI)
    from System.IO import MemoryStream
    from System.Speech.Synthesis import SpeechSynthesizer
    with _sapi_lock:
        s, buf = SpeechSynthesizer(), MemoryStream()
        try:
            s.SelectVoice(voice)
            s.Rate = _SAPI_RATE.get(rate, 0)
            s.SetOutputToWaveStream(buf)
            s.Speak(text)
            s.SetOutputToNull()
            return bytes(buf.ToArray())
        except Exception as e:                             # noqa: BLE001
            raise SpeechError("engine", str(e)[:200]) from e
        finally:
            s.Dispose()
            buf.Dispose()


# ---------------------------------------------------------------- the terminal app plays sound itself
_playing: subprocess.Popen | None = None


def play(wav: bytes) -> None:
    """Plays WAV bytes and returns at once (Windows: winsound; Linux: pw-play, paplay or aplay)."""
    global _playing
    stop()
    if sys.platform == "win32":
        import winsound
        threading.Thread(target=winsound.PlaySound, args=(wav, winsound.SND_MEMORY), daemon=True).start()
        return
    player = next((p for p in ("pw-play", "paplay", "aplay") if shutil.which(p)), None)
    if not player:
        raise SpeechError("no_player", "no sound player found (pw-play, paplay or aplay)")
    fd, name = tempfile.mkstemp(suffix=".wav", prefix="lanterna-say-")
    import os
    with os.fdopen(fd, "wb") as f:
        f.write(wav)
    _playing = subprocess.Popen([player, name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    threading.Thread(target=lambda p=_playing, n=name: (p.wait(), Path(n).unlink(missing_ok=True)), daemon=True).start()


def system_say(text: str, lang: str, rate: str = "normal") -> None:
    """Linux: the system's own speech (speech-dispatcher's spd-say)."""
    global _playing
    stop()
    exe = shutil.which("spd-say")
    if not exe:
        raise SpeechError("no_player", "spd-say is not installed")
    speed = ["-r", _SPD_RATE[rate]] if _SPD_RATE.get(rate, "0") != "0" else []
    _playing = subprocess.Popen([exe, "-w", "-l", lang, *speed, text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stop() -> None:
    global _playing
    if sys.platform == "win32":
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except (ImportError, RuntimeError):
            pass
    if _playing and _playing.poll() is None:
        _playing.terminate()
    _playing = None
    if shutil.which("spd-say") and sys.platform != "win32":
        subprocess.run(["spd-say", "-C"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
