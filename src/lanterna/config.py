"""User settings: a small JSON file in the per-user config folder. Keys never go here (see keys.py)."""
from __future__ import annotations

import json
import os
import time
import threading
from dataclasses import asdict, dataclass, field
from pathlib import Path

from platformdirs import user_config_dir, user_data_dir

_SAVING = threading.Lock()

APP = "Lanterna"


def config_dir() -> Path:
    p = Path(os.getenv("LANTERNA_HOME") or user_config_dir(APP, appauthor=False))
    p.mkdir(parents=True, exist_ok=True)
    return p


def data_dir() -> Path:
    p = Path(os.getenv("LANTERNA_HOME") or user_data_dir(APP, appauthor=False))
    p.mkdir(parents=True, exist_ok=True)
    return p


# providers.RETIRED (kept here too: config can't import providers)
RETIRED_IDS = ("github", "cerebras")

def _fix_types(s) -> None:
    """A value of the wrong kind (edited by hand, an old version, a damaged sync) goes back to its default, so one
    bad field never breaks the app where it is used."""
    for name, f in s.__dataclass_fields__.items():
        default = f.default_factory() if callable(f.default_factory) else f.default   # type: ignore[misc]
        value = getattr(s, name)
        if default is None:
            continue
        kind = type(default)
        if kind is bool:
            ok = isinstance(value, bool)
        elif kind in (int, float):
            ok = isinstance(value, (int, float)) and not isinstance(value, bool)
        else:
            ok = isinstance(value, kind)
        if not ok:
            setattr(s, name, default)


@dataclass
class Settings:
    lang: str = "en"                       # interface language: en | uk | it
    name: str = ""                         # how the assistant calls the user
    mode: str = "cloud"                    # cloud | local | auto
    provider: str = ""                     # first provider chosen at setup (groq | gemini | …)
    models: dict = field(default_factory=dict)   # preferred model per provider
    local_models: dict = field(default_factory=dict)   # Ollama picks: {"chat": name, "vision": name}
    auto_cloud: bool = True                # auto mode: send hard questions to online models
    update_check: bool = True              # look for a new version when the app starts
    update_tests: bool | None = None       # offer test versions (betas) too; None: as this copy is (a beta: yes)
    warn_private: bool = True              # a card number, IBAN, password, PIN or key for an online model: ask first
    theme: str = "dark"                    # the colors: dark, light or like the system (this computer, not synced)
    ai_titles: bool = True                 # a fast model names each new chat (one small extra request)
    follow_ups: bool = True                # 3 follow-up buttons under an answer (online side model only)
    compact_chats: bool = True             # long chats: a side model summarizes the older part
    ask_first: bool = True                 # big tasks: the model may ask 1-4 questions with options first
    auto_memory: bool = False              # a side model adds lasting facts about the user to Memory (shown, undoable)
    tray: bool = True                      # Windows: closing the window keeps Lanterna in the tray
    tray_told: bool = False                # the "still running in the tray" notice was shown once
    hotkey: str = "ctrl+shift+space"       # Windows: opens the quick-question window ("" = off)
    copied_text: bool = True               # the quick window offers Translate / Explain / Fix for text just copied
    hotkey_moved: bool = False             # the default hotkey was taken, so Lanterna picked a free one (once)
    voice: str = "off"                     # voice input: off | groq (online Whisper) | local (whisper.cpp on this PC)
    tts: str = "system"                    # reading answers aloud: off | system (the computer's voices) | piper
    tts_auto: bool = False                 # read each new answer aloud by itself
    tts_rate: str = "normal"               # how fast it reads: slow | normal | fast
    tts_voices: dict = field(default_factory=dict)  # {"piper:uk": "mykyta", "system:en": "Microsoft Zira Desktop"}
    voice_model: str = "small"             # the whisper.cpp model for local voice input: base | small | turbo
    work_dir: str = ""                     # the working folder the assistant may use ("" = none); new chats start with it
    chat_dirs: dict = field(default_factory=dict)   # {"thread id": folder} for chats with their own ("" = none)
    chat_roles: dict = field(default_factory=dict)  # {"thread id": "tutor" | "translator" | "proofreader"}
    chat_depths: dict = field(default_factory=dict)  # {"thread id": "quick" | "deep"}: how long it thinks (none = medium)
    chat_groups: list = field(default_factory=list)  # folders for chats made here, empty ones too (chats carry theirs)
    groups_closed: list = field(default_factory=list)  # folders folded in the list on the left
    instructions: str = ""                 # the user's own instructions for every chat (Settings → Chats)
    backup_dir: str = ""                   # where the weekly encrypted backup goes ("" = Documents\Lanterna backups)
    backup_last: float = 0                 # when the last automatic backup was made
    profile_at: float = 0                  # when name or language last changed (newest wins when syncing)
    prefs_at: float = 0                    # when the synced settings (sync.PREFS) last changed
    keys_at: dict = field(default_factory=dict)   # {"service": when its API key was saved or removed}
    sync_asked: bool = False               # the "sign in with Google" step was shown once
    pc_access: bool = True                 # the assistant may look at the user's folders, programs and PC settings
    tidy_weekly: bool = False              # once a week: a card to sort the new files in Downloads
    tidy_last: float = 0
    space_help: bool = False               # pc_space tool + a note when the disk is almost full
    local_fallback: bool = True            # cloud mode: a local model answers when online limits run out / offline
    space_last: float = 0
    remind_closed: bool = True             # reminders come when Lanterna is closed too (the system starts it for a
                                           # moment, see wake.py; this computer only, not synced)
    morning: bool = False                  # a short note for the day at morning_at (weather, reminders, tasks)
    morning_at: str = "08:00"
    morning_city: str = ""                 # the weather line; "" = no weather
    morning_last: str = ""                 # the day (YYYY-MM-DD) the last note was shown
    morning_thread: int = 0                # the chat the notes go to
    # Lanterna writes first (agent.py): a check once or twice a day, quiet hours, a limit a day, «Less of this»
    agent_on: bool = True
    agent_checks: int = 2                  # model checks a day: 0 (none), 1 (10:00) or 2 (10:00 and 18:30)
    agent_where: str = "chat"              # chat = into the chat it is about | one = all into one chat «From Lanterna»
    agent_notify: bool = True              # a system notification for each own message
    agent_cap: int = 8                     # own messages a day ("write me later" and reminders never count)
    agent_quiet_from: str = "23:00"
    agent_quiet_to: str = "07:30"
    agent_less: dict = field(default_factory=dict)   # {"mail": 1}: «Less of this» presses per topic
    agent_day: str = ""                    # the day agent_sent counts (YYYY-MM-DD)
    agent_sent: int = 0
    agent_slot: str = ""                   # the last check done ("YYYY-MM-DD#1")
    agent_held: list = field(default_factory=list)   # kept back in quiet hours / over the limit: the next digest
    agent_said: list = field(default_factory=list)   # the last own messages ({at, text}), so they aren't repeated
    agent_thread: int = 0                  # the chat «From Lanterna»
    agent_mail_seen: int = 0               # the newest mail uid the checks already looked at
    # how much Lanterna asks first (workspace.PC_MODES): "ask" = a card before every change, "semi" = only before
    # important ones (mail, GitHub, Drive, removing programs, outside tools; in Chrome: sending, deleting, downloads,
    # giving access), "full" = no cards. Linked: one mode for the computer and Chrome (Settings → Chrome unlinks them).
    pc_mode: str = "semi"
    browser_mode: str = "semi"
    # code mode (coder.py): "ask" = a card before every command and file change, "semi" = files change freely and a
    # kind of command asks once per chat, "full" = only push/publish, deleting and outside the folder ask
    code_mode: str = "semi"
    chat_code: dict = field(default_factory=dict)   # {"thread id": True}: chats in code mode
    modes_linked: bool = True
    browser_on: bool = True                # Lanterna talks to its Chrome extension (Settings → Chrome)
    # the phone (phone.py, this computer only, not synced): the user's own Telegram bot
    phone: str = ""                         # "" (off) | telegram
    phone_notices: bool = True             # reminders and Lanterna's own messages go to the phone too
    tg_bot: str = ""                        # the bot's @name (its token is in the system's secure store)
    tg_chat: int = 0                       # the paired Telegram chat; 0 = no phone is heard
    tg_who: str = ""                        # who paired it (@name), shown on the PC
    tg_since: float = 0
    tg_offset: int = 0                     # the next Telegram update to read
    tg_thread: int = 0                     # the chat «📱 Telegram» on the PC
    ntfy_server: str = ""                  # ntfy for notices ("" = ntfy.sh; the topic is in the secure store)
    phone_app: bool = False                # the app on the phone is on (the server and the tunnel start with Lanterna)
    ntfy_text: bool = True                 # the notice shows its text (else only that something came)
    browser_sites: dict = field(default_factory=dict)   # {"site": "allow"}: no cards for ordinary actions there (ask mode)
    browser_never: list = field(default_factory=list)   # sites Lanterna never touches in Chrome
    shortcuts: list = field(default_factory=list)       # [{"name": "news", "text": "…", "at": time}]: "/" in the chat box
    onboarded: bool = False

    @classmethod
    def load(cls) -> "Settings":
        f = config_dir() / "settings.json"
        try:
            raw = json.loads(f.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("not an object")
        except (OSError, ValueError) as e:
            if not f.with_suffix(".bak").exists():
                if not isinstance(e, FileNotFoundError):
                    from . import errlog
                    errlog.warn("settings", f"settings.json couldn't be read ({e}) and there is no good copy")
                return cls()
            # a damaged file (a power cut while saving, a disk error): the copy of the last good save, not a fresh
            # start that asks the language again and forgets every setting
            from . import errlog
            try:
                raw = json.loads(f.with_suffix(".bak").read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    raise ValueError("not an object")
                errlog.warn("settings", f"settings.json couldn't be read ({e}): the last good copy is used")
            except (OSError, ValueError):
                errlog.warn("settings", f"neither settings.json ({e}) nor its copy could be read")
                return cls()
        known = {k: v for k, v in raw.items() if k in cls.__dataclass_fields__}
        if known.get("provider") in RETIRED_IDS:                # a service that closed or stopped being free
            known["provider"] = ""
        s = cls(**known)
        _fix_types(s)
        return s

    def save(self) -> None:
        # one save at a time: the phone's threads, the scheduler and the window can save at the same moment
        with _SAVING:
            f = config_dir() / "settings.json"
            tmp = f.with_suffix(".tmp")
            text = json.dumps(asdict(self), ensure_ascii=False, indent=2)
            with open(tmp, "w", encoding="utf-8") as out:
                out.write(text)
                out.flush()
                os.fsync(out.fileno())                      # on the disk before it takes the old file's place
            for wait in (0.05, 0.2, 0.5, 1.0, 0):           # Windows: an antivirus or a backup program may hold it a moment
                try:
                    tmp.replace(f)
                    break
                except PermissionError:
                    if not wait:
                        raise
                    time.sleep(wait)
            try:                                            # the same text as settings.bak: what load falls back to
                f.with_suffix(".bak").write_text(text, encoding="utf-8")
            except OSError:
                pass
