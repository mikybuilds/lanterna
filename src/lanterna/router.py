"""Answers with the best available free model and moves to the next one when a limit is hit."""
from __future__ import annotations

import re
import threading
import time
from dataclasses import dataclass
from typing import Callable, Iterator

from . import keys
from .discovery import Candidate
from .providers import PROVIDERS, Client, ProviderError, Thought, ToolCalls

# How long to skip a model (or a whole provider) after each kind of failure, in seconds.
QUICK_SCORE = 70         # side jobs: a model near this score (good enough, fast), not the best one
MAX_WAIT = 12            # seconds worth waiting for a rate limit instead of failing
COOLDOWN = {"rate": 60, "network": 30, "timeout": 60 * 60, "dropped": 30, "other": 60, "bad_request": 24 * 3600,
            "auth": 3600, "empty": 30}
# A request the model refused because it was too long (a long chat, a big file) or about tools: not the model's fault
TOO_LONG = re.compile(r"context|too long|too large|maximum.{0,30}tokens|token limit|reduce the length|exceeds", re.I)
_ABOUT_TOOLS = re.compile(r"tool|function", re.I)
# Changes on the computer (careful=True): a model this many points under the best one that uses tools, and under
# WEAK_SCORE, makes more mistakes there (two cards for one program, a claim without a tool call). Before such a model
# takes over, a strong model's short limit (up to CAREFUL_WAIT seconds) is waited out once.
WEAK_GAP = 10
WEAK_SCORE = 80
CAREFUL_WAIT = 30
HEAVY_REST = 5 * 60       # a strong model that timed out thinking long over a big prompt (13.12: one such timeout
#                           put it to rest for an hour and more, and weak models wrote the code for the rest of the day)
# A code chat (careful): when only weak models are free but a strong one rests from its per-minute limit for at most
# CODE_WAIT seconds more, Lanterna waits for it rather than let a weak model write the code (a pastry shop's site went
# through nine models in one chat, 11.12, each fixing the last one's half-work). At most twice per answer.
CODE_WAIT = 65
CODE_WAITS = 2
CODE_SCORE = 84          # …and for code a model under this, and 4 points under the best one, counts as weak
WEAK_TEXT = ("{m} is a weaker model: it makes more mistakes with changes on the computer. Check each card before you "
             "confirm it.")                       # the line the window and the terminal app show (i18n has it)


@dataclass
class Switched:
    """Yielded by Router.stream when it moves to another model (the UI shows a small note)."""
    to: Candidate
    reason: str


@dataclass
class Weak:
    """Yielded when a clearly weaker model answers while changes are made on the computer (the UI shows one line)."""
    to: Candidate


@dataclass
class Waiting:
    """Yielded right before waiting for a strong model's short limit (the 'what I'm doing' line says so)."""
    model: Candidate
    seconds: float


class AllFailed(ProviderError):
    pass


def used_model(r) -> Candidate | None:
    """The model that answered in this thread (any router-like object; older ones only have .current)."""
    f = getattr(r, "used", None)
    return f() if callable(f) else getattr(r, "current", None)


class Router:
    def __init__(self, candidates: list[Candidate], client_for: Callable[[str], Client] | None = None,
                 clock: Callable[[], float] = time.monotonic, sleep: Callable[[float], None] = time.sleep):
        self.candidates = list(candidates)
        self._clients: dict[str, Client] = {}
        self._client_for = client_for or self._default_client
        self._until: dict[tuple[str, str], float] = {}     # (provider, model or "*") -> skip until
        self._why: dict[tuple[str, str], str] = {}         # the same keys -> the error kind ("rate" = its limit)
        self.no_tools = {(c.provider, c.model) for c in candidates if not c.tools}   # models that can't use tools
        self._clock = clock
        self._sleep = sleep
        self._short_wait: float | None = None
        self.current: Candidate | None = self.candidates[0] if self.candidates else None
        self._here = threading.local()                       # the model answering in this thread (answers run side by side)

    @staticmethod
    def _default_client(pid: str) -> Client:
        p = PROVIDERS[pid]
        if p.local:                                          # loading a model into memory can take a while
            return Client(p, None, timeout=300)
        return Client(p, keys.get_key(pid))

    def client(self, pid: str) -> Client:
        if pid not in self._clients:
            self._clients[pid] = self._client_for(pid)
        return self._clients[pid]

    def _cooling(self, c: Candidate) -> bool:
        now = self._clock()
        if self._until.get((c.provider, c.model), 0) > now or self._until.get((c.provider, "*"), 0) > now:
            return True
        from .health import HEALTH
        from .limits import TRACKER                      # a daily limit seen earlier, maybe before a restart
        return TRACKER.rest_until(c.provider, c.model) > time.time() or HEALTH.rest_until(c.provider, c.model) > time.time()

    def _cool(self, c: Candidate, e: ProviderError) -> None:
        secs = e.retry_after if e.kind == "rate" and e.retry_after else COOLDOWN.get(e.kind, 60)
        if e.kind == "bad_request" and TOO_LONG.search(str(e)):
            secs = 120                                   # this request was too big for it; a shorter one may fit
        whole_provider = e.kind in ("auth", "network") or getattr(e, "whole", False)   # (Cloudflare's day is used)
        if e.kind == "timeout" and getattr(e, "heavy", False):
            secs = HEAVY_REST                            # it thought long over a big prompt: back in a few minutes
        elif not PROVIDERS[c.provider].local and (e.kind == "timeout" or e.status == 404):
            from .health import HEALTH                   # hung or gone: remembered across restarts, longer each time
            secs = max(secs, HEALTH.bad(c.provider, c.model, "timeout" if e.kind == "timeout" else "gone"))
        key = (c.provider, "*" if whole_provider else c.model)
        self._until[key] = self._clock() + secs
        from . import errlog                             # which model fell out and why (never what was asked)
        errlog.info("model out", f"{c.provider}/{c.model}: {e.kind}{f' {e.status}' if e.status else ''}, "
                                 f"rests {int(secs)} s")
        self._why[key] = "rate" if e.kind == "rate" or getattr(e, "whole", False) else e.kind

    def resting(self) -> dict[str, float]:
        """"provider/model" -> seconds until it is tried again (after a limit, an error, or hanging earlier)."""
        from .health import HEALTH
        now, out = self._clock(), {}
        sick = HEALTH.resting()
        for c in self.candidates:
            left = max(self._until.get((c.provider, c.model), 0), self._until.get((c.provider, "*"), 0)) - now
            left = max(left, sick.get(f"{c.provider}/{c.model}", 0))
            if left > 0:
                out[f"{c.provider}/{c.model}"] = left
        return out

    def limited(self) -> dict[str, float]:
        """"provider/model" -> seconds until its limit is back: only models the service refused for their limit
        (not ones that hung or failed, which rest too but still have their limit)."""
        now, out = self._clock(), {}
        for c in self.candidates:
            left = max([self._until[k] - now for k in ((c.provider, c.model), (c.provider, "*"))
                        if k in self._until and self._why.get(k) == "rate"], default=0)
            if left > 0:
                out[f"{c.provider}/{c.model}"] = left
        return out

    def paused(self) -> dict[str, float]:
        """Resting for another reason (it hung, an error): "provider/model" -> seconds."""
        lim = self.limited()
        return {k: v for k, v in self.resting().items() if k not in lim}

    def begin_answer(self) -> None:
        """A new answer in this thread: the waits for a strong model start again."""
        self._here.code_waits = 0

    def available(self) -> list[Candidate]:
        return [c for c in self.candidates if not self._cooling(c)]

    def has_cloud(self) -> bool:
        return any(not PROVIDERS[c.provider].local for c in self.candidates)

    def weak(self, c: Candidate) -> bool:
        """Clearly weaker than the best model here that can use tools (for changes on the computer)."""
        best = max((o.score for o in self.candidates if (o.provider, o.model) not in self.no_tools), default=0)
        return c.score < WEAK_SCORE and best - c.score >= WEAK_GAP

    def code_weak(self, c: Candidate) -> bool:
        """Weaker than the best model here for writing code (a "lite" model, a small open one)."""
        best = max((o.score for o in self.candidates if (o.provider, o.model) not in self.no_tools), default=0)
        return c.score < CODE_SCORE and best - c.score >= 4

    def stream(self, messages: list[dict], need_vision: bool = False,
               tools: list[dict] | None = None, tool_choice: str = "auto",
               prefer_cloud: bool = False, careful: bool = False, depth: str = "") -> Iterator["str | Switched | ToolCalls"]:
        """Best model first; on a limit, the next one. If every model is briefly rate-limited
        (the service says "try again in a few seconds"), wait once and try again.
        prefer_cloud: try online models before local ones (auto mode, hard question).
        careful: changes on the computer: a strong model's short limit is waited out before a weak model takes
        over (Waiting), and a weak model that answers is announced (Weak).
        depth: how long the model thinks ("quick" | "deep"; "" = as usual), in each service's own words."""
        self._here.short_wait = None                     # per answer: answers run side by side on one router
        self._here.prefer_cloud = prefer_cloud
        try:
            yield from self._stream_once(messages, need_vision, tools, tool_choice, careful, depth)
            return
        except AllFailed as e:
            wait = self._here.short_wait
            if e.kind != "rate" or wait is None or wait > MAX_WAIT:
                raise
        self._sleep(wait + 0.5)
        now = self._clock()
        for k, until in list(self._until.items()):
            if until - now <= COOLDOWN["rate"] + 1:          # forget the short rate cooldowns, keep the rest
                self._until.pop(k, None)
        yield from self._stream_once(messages, need_vision, tools, tool_choice, careful, depth)

    def _strong_back(self, order: list[Candidate], need_vision: bool) -> "tuple[Candidate, float] | None":
        """Only weak models are free now, but a strong one rests from its per-minute limit for a short while: that
        model and the seconds left (None = no need to wait, or nothing worth waiting for)."""
        if getattr(self._here, "code_waits", 0) >= CODE_WAITS:
            return None
        fit = lambda c: (c.vision or not need_vision) and (c.provider, c.model) not in self.no_tools   # noqa: E731
        if any(fit(c) and not self.code_weak(c) for c in order):
            return None
        now, best = self._clock(), None
        for c in self.candidates:
            key = (c.provider, c.model)
            left = self._until.get(key, 0) - now
            if not fit(c) or self.code_weak(c) or c in order or self._why.get(key) != "rate" or not 0 < left <= CODE_WAIT:
                continue
            if self._until.get((c.provider, "*"), 0) > now:
                continue
            from .health import HEALTH
            from .limits import TRACKER
            if TRACKER.rest_until(c.provider, c.model) > time.time() or HEALTH.rest_until(c.provider, c.model) > time.time():
                continue                                                # a day's limit or a hung model: not soon
            if best is None or c.score > best[0].score or c.score == best[0].score and left < best[1]:
                best = (c, left)
        if best is not None:
            self._here.code_waits = getattr(self._here, "code_waits", 0) + 1
        return best

    def _worth_waiting(self, c: Candidate, e: ProviderError, rest: list[Candidate], need_vision: bool,
                       able: bool) -> bool:
        """A strong model's limit ends soon and only weak models (or none) could answer instead."""
        if e.kind != "rate" or e.retry_after is None or e.retry_after > CAREFUL_WAIT or self.weak(c):
            return False
        could = [o for o in rest if (o.vision or not need_vision) and not (able and (o.provider, o.model) in self.no_tools)]
        return all(self.weak(o) for o in could)

    def _stream_once(self, messages: list[dict], need_vision: bool, tools: list[dict] | None,
                     tool_choice: str, careful: bool = False, depth: str = "") -> Iterator["str | Switched | ToolCalls"]:
        if need_vision and not any(c.vision for c in self.candidates):
            raise ProviderError("vision", "No model that understands photos")
        last: ProviderError | None = None
        order = self.available()
        if careful and tools:
            back = self._strong_back(order, need_vision)
            if back is not None:                                       # a strong model back soon: worth the wait
                c, secs = back
                yield Waiting(c, secs)
                self._sleep(secs + 0.5)
                self._until.pop((c.provider, c.model), None)
                order = self.available()
        if getattr(self._here, "prefer_cloud", False):
            order.sort(key=lambda c: PROVIDERS[c.provider].local)      # stable: cloud models keep their ranking
        if need_vision:
            order.sort(key=lambda c: not c.photo)                       # the local photo model first
        # with tools on offer, a model that can't call them answers only when no model that can is free: otherwise
        # it can't do anything and only says it does ("installing…, almost done")
        lacks = lambda c: (c.provider, c.model) in self.no_tools   # noqa: E731
        able = bool(tools) and any(not lacks(c) and (c.vision or not need_vision) for c in order)
        if able:
            order.sort(key=lacks)
        # a model already known to be resting (limit reached earlier) is skipped quietly, without a "switched" note
        first = self.current if self.current in order and not (able and lacks(self.current)) \
            else next((c for c in order if c.vision or not need_vision), None)
        waited = False
        seen: list[ProviderError] = []
        for n, c in enumerate(order):
            if need_vision and not c.vision:
                continue
            if c is not first:
                yield Switched(c, last.kind if last else "")
            while True:                                     # twice only after waiting out a strong model's limit
                self.current = self._here.c = c
                started = maybe_no_tools = False
                use_tools = tools if tools and (c.provider, c.model) not in self.no_tools else None
                try:
                    client = self.client(c.provider)
                    attempts = [(use_tools, tool_choice)] if use_tools else [(None, "auto")]
                    if use_tools and tool_choice != "auto":
                        attempts.append((use_tools, "auto"))          # some services refuse "required"
                    if use_tools:
                        attempts.append((None, "auto"))               # and some models refuse tools at all
                    for i, (tl, choice) in enumerate(attempts):
                        try:
                            kw = {"depth": depth} if depth else {}
                            for piece in client.stream_chat(c.model, messages, tools=tl, tool_choice=choice, **kw):
                                # a thought summary isn't the answer yet: if the model stops here, the next one answers
                                if not started and not isinstance(piece, Thought):
                                    if careful and self.weak(c):
                                        yield Weak(c)                 # it really answers: say so once, before it
                                    started = True
                                yield piece
                            if tl is None and maybe_no_tools:         # it answered once the tools were left out
                                self.no_tools.add((c.provider, c.model))
                            break
                        except ProviderError as e:
                            if started or e.kind != "bad_request" or i == len(attempts) - 1:
                                raise
                            if attempts[i + 1][0] is None:
                                if not _ABOUT_TOOLS.search(str(e)):   # maybe something else (too long): see first
                                    maybe_no_tools = True
                                    continue
                                self.no_tools.add((c.provider, c.model))
                                if any(not lacks(o) and (o.vision or not need_vision) for o in order[n + 1:]):
                                    raise ProviderError("tools", "this model can't use tools") from e   # try one that can
                    if not PROVIDERS[c.provider].local:
                        from .health import HEALTH
                        HEALTH.good(c.provider, c.model)      # it answered: an old "hung" mark goes away
                    self._until.pop((c.provider, c.model), None)     # and it isn't resting any more
                    return
                except ProviderError as e:
                    if started:                                 # the answer was half-way: don't mix two models
                        if e.kind in ("timeout", "dropped"):    # but the next answer starts with another one
                            self._cool(c, e)
                        raise
                    if careful and not waited and self._worth_waiting(c, e, order[n + 1:], need_vision, able):
                        waited = True                           # once per answer; then the next model, as usual
                        yield Waiting(c, e.retry_after)
                        self._sleep(e.retry_after + 0.5)
                        continue
                    if e.kind == "tools":
                        pass                                    # fine for plain chats: it isn't put to rest
                    elif e.kind == "bad_request" and any(m.get("role") == "tool" for m in messages):
                        # refused in the middle of a tool round (often history another model left): not the model's fault
                        self._cool(c, ProviderError("other", str(e), e.status))
                    else:
                        self._cool(c, e)
                    if e.kind == "rate" and e.retry_after is not None:
                        w = getattr(self._here, "short_wait", None)
                        self._here.short_wait = e.retry_after if w is None else min(w, e.retry_after)
                    last, first = e, None
                    seen.append(e)
                    break
        # what the user is told: a limit if any model was only out of limits (it comes back), else the last failure
        why = next((x for x in seen if x.kind == "rate"), last)
        raise AllFailed(why.kind if why else "rate", str(why) if why else "No free model is available right now",
                        retry_after=why.retry_after if why else None)

    def used(self) -> Candidate | None:
        """The model that answered in this thread; other answers running at the same time don't change it."""
        return getattr(self._here, "c", None) or self.current

    def supports_tools(self) -> bool:
        c = self.current
        return bool(c) and (c.provider, c.model) not in self.no_tools

    def quick_order(self) -> list[Candidate]:
        """Models for small side jobs (a chat title, follow-up ideas): fast and with generous limits.
        Online: not Gemini (5 requests a minute, kept for answers), a mid-size model rather than the best one.
        Local only: the local models. The answering model is never changed."""
        order = self.available()
        cloud = [c for c in order if not PROVIDERS[c.provider].local]
        pool = cloud or order
        return sorted(pool, key=lambda c: (c.provider == "gemini", abs(c.score - QUICK_SCORE), c.latency or 99))

    def quick(self, messages: list[dict], tries: int = 2) -> str:
        """One short non-streamed answer for a side job; "" when nothing answers (side jobs never break the chat)."""
        for c in self.quick_order()[:tries]:
            try:
                return self.client(c.provider).chat(c.model, messages, temperature=0.3)
            except ProviderError as e:
                self._cool(c, e)
        return ""

    def lacks_tools(self) -> bool:
        """True when the model that will answer next is known not to call tools: with tools on offer, stream() picks
        a model that can whenever one is free, so only when none of the free ones can."""
        order = self.available()
        return bool(order) and all((c.provider, c.model) in self.no_tools for c in order)

    def close(self) -> None:
        for c in self._clients.values():
            c.close()
