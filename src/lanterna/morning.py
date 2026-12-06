"""Morning summary: once a day, at the time the user picked, a short note for the day — the weather in their
city, today's reminders and regular tasks. Made on this computer without a model (only the weather comes from
Open-Meteo, and only if a city is set). Off by default (Settings → Reminders).

The window draws it as one card of the day from `card` (kept with the message, under "morning" in its sources,
the way pc_disk's figure is kept); the text is what the terminal app, the notification and other computers show.
A new note takes the place of the last one in its chat while nothing else was said there, so the chat holds
today's card, not a column of old mornings."""
from __future__ import annotations

import datetime as dt
import json

import httpx

from .i18n import t
from .tasks import DAYS, clean_time, title

LATEST_HOUR = 12          # the PC was off all morning: no "good morning" after noon
MAX_ITEMS = 8
# Open-Meteo's weather codes (WMO) by what the window draws and says
SKIES = (("clear", (0,)), ("partly", (1, 2)), ("cloudy", (3,)), ("fog", (45, 48)),
         ("snow", (71, 73, 75, 77, 85, 86)), ("storm", (95, 96, 99)))
SKY_WORDS = {"clear": "Clear sky", "partly": "Partly cloudy", "cloudy": "Cloudy", "fog": "Fog", "rain": "Rain",
             "snow": "Snow", "storm": "Thunderstorm"}
_EMOJI = {"clear": "☀️", "partly": "⛅", "cloudy": "☁️", "fog": "🌫", "rain": "🌧", "snow": "🌨", "storm": "⛈"}


def sky_kind(code: int | None) -> str:
    """clear | partly | cloudy | fog | rain | snow | storm ("" when there is no code)."""
    if code is None:
        return ""
    return next((k for k, codes in SKIES if code in codes), "storm" if code >= 95 else "rain")


def sky(code: int | None) -> str:
    """An emoji for an Open-Meteo weather code, for the text (the window draws its own icons)."""
    return _EMOJI.get(sky_kind(code), "🌡")


def weather_today(place: str, lang: str, http: httpx.Client | None = None) -> dict | None:
    """{place, tmin, tmax, rain, code} for today, or None (no such place, no internet)."""
    from .tools import FORECAST_URL, GEO_URL, _http
    if not (place or "").strip():
        return None
    c = http or _http()
    try:
        g = c.get(GEO_URL, params={"name": place.strip(), "count": 1, "language": lang, "format": "json"}).json()
        if not g.get("results"):
            return None
        p = g["results"][0]
        f = c.get(FORECAST_URL, params={"latitude": p["latitude"], "longitude": p["longitude"], "timezone": "auto",
                                        "forecast_days": 1, "daily": "weather_code,temperature_2m_max,"
                                        "temperature_2m_min,precipitation_probability_max"}).json()
        d = f["daily"]
        return {"place": p.get("name") or place, "tmin": round(d["temperature_2m_min"][0]),
                "tmax": round(d["temperature_2m_max"][0]), "rain": d["precipitation_probability_max"][0],
                "code": d["weather_code"][0]}
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        return None
    finally:
        if http is None:
            c.close()


def _deg(x) -> str:
    return f"{'+' if x > 0 else ''}{x}"


def card(store, name: str, city: str, lang: str, now: dt.datetime, weather=weather_today) -> dict:
    """What the day's note says, as data: {date, day, hello, weather, items, more}. weather: {place, tmin, tmax,
    rain, sky} or {place, error: True} (no answer) or None (no city); items: today's reminders and regular tasks by
    time, [{at, text, kind: reminder|task, repeat}]. Words are already in the interface language."""
    tr = lambda s, **kw: t(s, lang, **kw)                 # noqa: E731
    day = f"{tr(DAYS[now.weekday()])}, {now:%d.%m}"
    out = {"v": 1, "date": now.strftime("%Y-%m-%d"), "day": day,
           "hello": tr("Good morning, {name}!", name=name) if name else tr("Good morning!"), "weather": None}
    if city.strip():
        try:
            w = weather(city, lang)
        except Exception:  # noqa: BLE001 - the weather must never stop the note
            w = None
        out["weather"] = ({"place": str(w["place"]), "tmin": w["tmin"], "tmax": w["tmax"], "rain": w["rain"],
                           "sky": sky_kind(w["code"])} if w else {"place": city.strip(), "error": True})
    end = dt.datetime.combine(now.date() + dt.timedelta(days=1), dt.time()).timestamp()
    items = [{"due": r["due"], "text": r["text"], "kind": "reminder", "repeat": bool(r.get("repeat"))}
             for r in store.reminders() if r["due"] < end]
    items += [{"due": x["next"], "text": title(x), "kind": "task", "repeat": x.get("every") != "once"}
              for x in store.tasks() if not x["paused"] and x["next"] < end]
    items.sort(key=lambda x: x["due"])
    out["items"] = [{"at": dt.datetime.fromtimestamp(x.pop("due")).strftime("%H:%M"), **x} for x in items[:MAX_ITEMS]]
    out["more"] = max(0, len(items) - MAX_ITEMS)
    return out


def text(c: dict, lang: str) -> str:
    """The card as plain text: for the terminal app, the notification and computers that get it through sync."""
    tr = lambda s, **kw: t(s, lang, **kw)                 # noqa: E731
    lines = [f"{c['hello']} {tr('Today is {day}.', day=c['day'])}"]
    w = c.get("weather")
    if w and w.get("error"):
        lines.append("🌡 " + tr("Couldn't get the weather for {place} right now.", place=w["place"]))
    elif w:
        lines.append(f"{_EMOJI.get(w['sky'], '🌡')} " + tr("{place}: {min}…{max}°C, chance of rain {rain}%",
                     place=w["place"], min=_deg(w["tmin"]), max=_deg(w["tmax"]),
                     rain=w["rain"] if w["rain"] is not None else "?"))
    if c["items"]:
        lines.append(tr("Today:"))
        lines += [f"• {x['at']} {'🔁 ' if x['kind'] == 'task' and x.get('repeat', True) else ''}{x['text']}" for x in c["items"]]
        if c.get("more"):
            lines.append(f"• … +{c['more']}")
    else:
        lines.append(tr("Nothing planned for today."))
    return "\n".join(lines)


def build(store, name: str, city: str, lang: str, now: dt.datetime, weather=weather_today) -> str:
    """The note as text, in the interface language."""
    return text(card(store, name, city, lang, now, weather), lang)


def keep(c: dict) -> str:
    """The message's sources field for a card."""
    return json.dumps({"morning": c}, ensure_ascii=False)


def view(raw: str) -> dict:
    """The card kept with a message, for the window; {} when there is none or it doesn't look like one."""
    try:
        data = json.loads(raw or "{}")
    except ValueError:
        return {}
    c = data.get("morning") if isinstance(data, dict) else None
    if not isinstance(c, dict) or c.get("v") != 1 or not isinstance(c.get("items"), list):
        return {}
    w = c.get("weather")
    if isinstance(w, dict) and not w.get("error"):
        w = {"place": str(w.get("place", ""))[:60], "tmin": _num(w.get("tmin")), "tmax": _num(w.get("tmax")),
             "rain": _num(w.get("rain")), "sky": w.get("sky") if w.get("sky") in SKY_WORDS else ""}
    elif isinstance(w, dict):
        w = {"place": str(w.get("place", ""))[:60], "error": True}
    else:
        w = None
    items = [{"at": clean_time(str(x.get("at", "")), "--:--"), "text": str(x.get("text", ""))[:200],
              "kind": "task" if x.get("kind") == "task" else "reminder", "repeat": x.get("repeat") is True}
             for x in c["items"][:MAX_ITEMS] if isinstance(x, dict)]
    return {"date": str(c.get("date", ""))[:10], "day": str(c.get("day", ""))[:40], "hello": str(c.get("hello", ""))[:80],
            "weather": w, "items": items, "more": _num(c.get("more")) or 0}


def _num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def is_card(raw: str) -> bool:
    return bool(view(raw))


def due(on: bool, at: str, last: str, now: dt.datetime) -> bool:
    """Time for today's note: it's on, the time has come, it's still morning, and today's was not shown yet."""
    if not on or last == now.strftime("%Y-%m-%d"):
        return False
    hh, mm = (int(x) for x in clean_time(at).split(":"))
    return (now.hour, now.minute) >= (hh, mm) and now.hour < max(LATEST_HOUR, hh + 2)
