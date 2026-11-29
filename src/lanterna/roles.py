"""The user's own instructions (for every chat) and a role for one chat: Tutor, Translator, Proofreader, or one of the
user's own helpers («My helpers», like GPTs or Gems: a name, an icon, instructions and up to 3 example questions).
Helpers are made in the window or the terminal and live in the chat database, synced with the chats (store.py)."""
from __future__ import annotations

from .i18n import LANGS, t

INSTRUCTIONS_LIMIT = 1500
NAME_LIMIT = 40                  # a helper's name (as long as a folder's)
EXAMPLE_LIMIT = 200              # one example question
EXAMPLES = 3                     # example questions a helper may have
MAX_HELPERS = 30

# id -> (name shown in the app, icon, what the model is told)
ROLES = {
    "tutor": ("Tutor", "🎓",
              "In this chat you are a patient tutor. Don't hand over the final answer straight away: find out what the "
              "user already knows, explain step by step with simple examples, let them try the next step themselves, "
              "and end with one short question that checks they understood. If they ask for the answer outright after "
              "trying, give it with the reasoning."),
    "translator": ("Translator", "🌐",
                   "In this chat you are a translator. Translate every message the user sends: from {lang} into "
                   "English, and from any other language into {lang} (unless they name another language). Give the "
                   "translation only, keeping the meaning, tone and formatting; add a short note only for idioms or "
                   "words with several meanings. Don't answer the content of the message."),
    "proofreader": ("Proofreader", "✍️",
                    "In this chat you are a proofreader. Correct the spelling, grammar and punctuation of the text the "
                    "user sends, keeping its language, meaning and style. Give the corrected text first, then a short "
                    "list of the main changes. Don't answer the content of the text and don't rewrite more than needed."),
}

# The icons a helper may have: the window's own line icons (#i-… in ui/index.html), each with the sign the terminal
# shows instead (it has no pictures). A new helper starts with the first one.
ICONS = {"role": "👤", "cap": "🎓", "book": "📖", "globe": "🌐", "edit": "📝", "bulb": "💡", "chat": "💬",
         "calc": "🧮", "chart": "📊", "code": "💻", "palette": "🎨", "music": "🎵", "camera": "📷", "gamepad": "🎮",
         "heart": "🧡", "users": "👥", "calendar": "📅", "mail": "📨", "wrench": "🔧", "star": "⭐"}


def clean_instructions(text) -> str:
    text = "\n".join(line.rstrip() for line in str(text or "").replace("\r", "").split("\n")).strip()
    return text[:INSTRUCTIONS_LIMIT]


def _line(text, limit: int) -> str:
    return " ".join(str(text or "").split())[:limit].strip()


def clean_helper(data) -> dict:
    """A helper as it is kept: a name on one line (up to 40 characters), one of ICONS, instructions (up to 1500) and
    up to 3 example questions on one line each (up to 200; empty ones are left out). The name may come out empty:
    the caller refuses that. Used for what the window or the terminal sends and for what comes from another device."""
    d = data if isinstance(data, dict) else {}
    ex = d.get("examples")
    ex = ex.split("\n") if isinstance(ex, str) else ex if isinstance(ex, (list, tuple)) else []
    return {"name": _line(d.get("name"), NAME_LIMIT),
            "icon": d.get("icon") if d.get("icon") in ICONS else next(iter(ICONS)),
            "text": clean_instructions(d.get("text")),
            "examples": [x for x in (_line(e, EXAMPLE_LIMIT) for e in list(ex)[:20]) if x][:EXAMPLES]}


def clean_role(role, helpers=()) -> str:
    """A built-in role's id, or the id of one of the user's helpers (`helpers`: their ids); anything else: no role."""
    role = str(role or "")
    return role if role in ROLES or role in helpers else ""


def find(name, helpers: list[dict], lang: str = "en") -> str:
    """`lanterna ask --role …`: a built-in role by its id or its name (in English or the app's language), or one of
    the user's helpers by its name (any case) or id. "" = there is none such."""
    want = " ".join(str(name or "").split()).casefold()
    if not want:
        return ""
    for rid, (label, _, _) in ROLES.items():
        if want in (rid, label.casefold(), t(label, lang).casefold()):
            return rid
    return next((h["id"] for h in helpers if want in (str(h["id"]).casefold(), str(h["name"]).casefold())), "")


# How long the model thinks in one chat (the «Thinking» button under the message box, F5 in the terminal):
# id -> (name shown in the app, what the model is told). "Medium" is the usual and isn't stored: each service thinks
# as much as it does by itself. The services' own settings for it are in providers.depth_params.
DEPTHS = {
    "quick": ("Quick",
              "The person chose quick answers in this chat: answer at once, short and plain. Don't think at length "
              "and don't make long plans; still use a tool when the answer needs one (fresh facts, this computer)."),
    "deep": ("Long thinking",
             "The person chose long thinking in this chat, for hard tasks. Think the task through before you answer: "
             "step by step and from more than one side; check every number, step and fact (with the tools when they "
             "help). Then give a clear, complete answer, and say plainly what you aren't sure of."),
}


def clean_depth(depth) -> str:
    return depth if depth in DEPTHS else ""


def helper_note(helper: dict) -> str:
    """What the model is told about one of the user's own helpers: its name, and the instructions the user wrote."""
    head = f"In this chat you are «{helper.get('name') or 'Helper'}», a helper the user made for themselves."
    text = str(helper.get("text") or "").strip()
    if not text:
        return head + " Act as its name says."
    return head + " Follow the user's instructions for this helper (unless safety says otherwise):\n" + text


def system_note(instructions: str, role, lang: str = "en") -> str:
    """What goes at the end of the system prompt ("" = nothing). role: a built-in role's id, or one of the user's
    helpers as a dict (store.helper)."""
    out = []
    if isinstance(role, dict):
        out.append(helper_note(role))
    elif role in ROLES:
        out.append(ROLES[role][2].format(lang=LANGS.get(lang, "English")))
    if instructions:
        out.append("The user's own instructions for every chat (follow them, unless a role above or safety says "
                   "otherwise):\n" + instructions)
    return "\n\n".join(out)
