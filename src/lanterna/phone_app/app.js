// Lanterna on the phone: chats with Lanterna on the computer (phoneapp.py on the computer).
// The computer's address changes each time its tunnel starts; the app finds it again in a secret ntfy topic.
"use strict";

const NTFY = "https://ntfy.sh";
const ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
const TUNNEL = /^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/;
const KEY = "lanterna-app";
const MAX_FILE = 8 * 1024 * 1024;          // one attached file (a photo is made smaller first)
const MAX_FILES = 4;

const S = (() => { try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch { return {}; } })();
const save = () => localStorage.setItem(KEY, JSON.stringify(S));
let STR = {}, lang = S.lang || (navigator.language || "en").slice(0, 2).toLowerCase();
// the open chat; text = the answer coming in (it is drawn again when the chat is painted again)
let current = { tid: 0, sid: "", title: "", text: "", role: "" };
let ROLES = null;                          // the roles a chat may have (asked once)
let attached = [];                         // files picked for the next message: {name, data, thumb}
// the QR code on the computer opens the app with the code after # (that part never reaches the page's server);
// it is taken off the address at once, so it isn't kept in the history or on the home screen
// From the fixed page the link also names the computer's tunnel (&t=), so the phone reaches it without ntfy.
let linkCode = "", linkTunnel = "";
if (location.hash) {
  try {
    const [code, ...rest] = decodeURIComponent(location.hash.slice(1)).split("&");
    const name = new URLSearchParams(rest.join("&")).get("t") || "";
    linkCode = code;
    if (/^[a-z0-9-]{1,63}$/.test(name)) linkTunnel = "https:" + "//" + name + ".trycloudflare.com";   // (split: not an address in the sources)
  } catch { /* not a code */ }
  history.replaceState(null, "", location.pathname + location.search);
}
const standalone = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;

const $ = (sel, el = document) => el.querySelector(sel);
const app = $("#app");
const sleep = ms => new Promise(r => setTimeout(r, ms));
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function t(s, kw) {
  let x = (STR[lang] && STR[lang][s]) || s;
  for (const k in kw || {}) x = x.split("{" + k + "}").join(kw[k]);
  return x;
}

function timeout(ms) {
  return typeof AbortSignal !== "undefined" && AbortSignal.timeout ? AbortSignal.timeout(ms) : undefined;
}

async function loadStrings() {
  try {
    const r = await fetch("strings.json", { cache: "no-cache" });
    if (r.ok) STR = await r.json();
  } catch { /* the English words then */ }
  document.documentElement.lang = lang;
}

// ---------------------------------------------------------------- icons (line icons, like the window's)
const ICON = {
  back: '<path d="M15 5l-7 7 7 7"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
  memory: '<path d="M7 3.5h10a1 1 0 0 1 1 1V21l-6-4-6 4V4.5a1 1 0 0 1 1-1z"/>',
  dots: '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
  clip: '<path d="M20 11.5l-8 8a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L9.7 17.2a1.7 1.7 0 0 1-2.4-2.4L15 7"/>',
  send: '<path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/>',
  stop: '<rect x="7" y="7" width="10" height="10" rx="1.5"/>',
  copy: '<rect x="8.5" y="8.5" width="11" height="11" rx="1.5"/><path d="M15.5 8.5V6a1.5 1.5 0 0 0-1.5-1.5H6A1.5 1.5 0 0 0 4.5 6v8A1.5 1.5 0 0 0 6 15.5h2.5"/>',
  again: '<path d="M19.5 12a7.5 7.5 0 1 1-2.2-5.3"/><path d="M19.5 4.5v4h-4"/>',
  file: '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8z"/><path d="M14 3.5V8h4.5M9 13h6M9 16.5h4"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  pen: '<path d="M4.5 19.5l1-4L16 5a2 2 0 0 1 3 3L8.5 18.5z"/>',
  role: '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20a7 7 0 0 1 14 0"/>',
  trash: '<path d="M4.5 7h15M10 7V4.5h4V7M6.5 7l1 13h9l1-13"/>',
};
const icon = (id, size = 22) => `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[id]}</svg>`;

// ---------------------------------------------------------------- finding the computer
// A paired phone sends its token only to its own computer. A new address (from the ntfy topic, where anyone who
// knows the topic can post) must first prove it knows the token: Lanterna keeps only its hash and answers a random
// question with an HMAC made from that hash. The address the phone already uses, and the page's own, need no proof.
async function ping(base, pairing = false) {
  if (!base) return false;
  const check = !pairing && !!S.token && base !== S.base && base !== location.origin && !!(window.crypto && crypto.subtle);
  const nonce = check ? rid().replace(/-/g, "") : "";
  try {
    const r = await fetch(base + "/api/ping" + (nonce ? "?n=" + nonce : ""), { cache: "no-store", signal: timeout(6000) });
    if (!r.ok) return false;
    const j = await r.json();
    if (j.lanterna !== 1) return false;
    // the proof must be for this very address: one passed on from the real computer is for another (b30)
    return !check || (Array.isArray(j.bound) && j.bound.includes(await proof(nonce, new URL(base).host)));
  } catch { return false; }
}

const hex = buf => [...new Uint8Array(buf)].map(x => x.toString(16).padStart(2, "0")).join("");

async function proof(nonce, host = "") {
  const enc = new TextEncoder();
  const hash = hex(await crypto.subtle.digest("SHA-256", enc.encode(S.token)));
  const key = await crypto.subtle.importKey("raw", enc.encode(hash), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", key, enc.encode("lanterna-ping:" + nonce + (host ? "|" + host.toLowerCase() : ""))));
}

// a tunnel just made can take a few seconds before its name is known everywhere
async function pingSoon(base, pairing = false) {
  for (let i = 0; i < 3; i++) {
    if (await ping(base, pairing)) return true;
    if (i < 2) await sleep(2500);
  }
  return false;
}

async function fromNtfy(server, topic) {
  try {
    const r = await fetch(`${server}/${encodeURIComponent(topic)}/json?poll=1&since=all`, { cache: "no-store", signal: timeout(10000) });
    if (!r.ok) return "";
    const urls = (await r.text()).split("\n").map(l => { try { return JSON.parse(l); } catch { return {}; } })
      .filter(m => m.event === "message" && TUNNEL.test(m.message || "")).map(m => m.message);
    return urls.length ? urls[urls.length - 1] : "";
  } catch { return ""; }
}

async function pairTopic(code) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode("lanterna-pair:" + code));
  return "lanterna-pair-" + [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("").slice(0, 40);
}

async function findComputer() {
  if (await ping(S.base)) return true;
  if (S.base !== location.origin && location.protocol !== "file:" && await ping(location.origin)) {
    S.base = location.origin; save(); return true;
  }
  if (S.topic) {
    const url = await fromNtfy(S.ntfy || NTFY, S.topic);
    if (url && await ping(url)) { S.base = url; save(); return true; }
  }
  return false;
}

// One way to talk to the computer: every call has a time limit; when the computer doesn't answer (Lanterna started
// again and has a new address, the phone slept), the address is looked up again and the call is tried once more.
// A send carries its own id, so trying it again never sends it twice.
let refinding = null;
async function refind() {
  if (!refinding) refinding = (async () => {
    const note = $("#net");
    if (note) note.hidden = false;
    try { return await findComputer(); } finally { refinding = null; if ($("#net")) $("#net").hidden = true; }
  })();
  return refinding;
}

// Like fetch, but it says how much of a big body (attached files) has gone out, and it can be cancelled.
function upload(url, body, headers, wait, up) {
  return new Promise((ok, no) => {
    if (up.cancelled) return no(new Error("cancel"));
    const x = new XMLHttpRequest();
    x.open("POST", url);
    for (const [k, v] of Object.entries(headers)) x.setRequestHeader(k, v);
    x.timeout = wait;
    x.upload.onprogress = e => { if (e.lengthComputable && up.progress) up.progress(e.loaded / e.total); };
    x.onload = () => ok({ status: x.status, ok: x.status >= 200 && x.status < 300, json: async () => JSON.parse(x.responseText || "{}") });
    x.onerror = x.ontimeout = () => no(new Error("net"));
    x.onabort = () => no(new Error("cancel"));
    up.cancel = () => { up.cancelled = true; x.abort(); };
    x.send(body);
  });
}

async function call(name, args = {}, wait = 20000, up = null) {
  for (let i = 0; ; i++) {
    let r;
    const headers = { "Authorization": "Bearer " + S.token, "Content-Type": "application/json" };
    try {
      r = up ? await upload(S.base + "/api/" + name, JSON.stringify(args), headers, wait, up)
        : await fetch(S.base + "/api/" + name, {
          method: "POST", cache: "no-store", body: JSON.stringify(args), signal: timeout(wait), headers
        });
    } catch (e) {
      if (e.message === "cancel" || (up && up.cancelled)) throw new Error("cancel");
      if (i === 0 && await refind()) continue;
      throw new Error("net");
    }
    if (r.status === 401) { forgotten(); throw new Error("token"); }
    if ([502, 503, 504, 520, 521, 522, 523, 524, 530].includes(r.status)) {
      if (i === 0 && (r.status === 503 ? (await sleep(1500), true) : await refind())) continue;
      throw new Error("net");
    }
    if (r.status === 500) throw new Error("server");
    if (!r.ok) throw new Error("HTTP " + r.status);
    return r.json();
  }
}

const rid = () => (crypto.randomUUID ? crypto.randomUUID() : [...crypto.getRandomValues(new Uint8Array(16))].map(x => x.toString(16).padStart(2, "0")).join(""));

// ---------------------------------------------------------------- the frame: header, the part that scrolls, the bottom
// The app is as tall as what is visible (the keyboard takes the rest), so the header with Back never scrolls away
// and nothing sits under the status bar, the island or the home bar.
function fit() {
  const vv = window.visualViewport;
  const h = vv ? vv.height : window.innerHeight;
  document.documentElement.style.setProperty("--app-h", h + "px");
  app.style.top = (vv ? vv.offsetTop : 0) + "px";
  app.classList.toggle("kb", !!vv && window.innerHeight - vv.height > 120);    // the keyboard is open
}
if (window.visualViewport) {
  visualViewport.addEventListener("resize", fit);
  visualViewport.addEventListener("scroll", fit);
}
addEventListener("resize", fit);

function screen(top, body, bottom = "") {
  queueMicrotask(() => { if (!$("#net")) app.insertAdjacentHTML("afterbegin", `<div class="net" id="net" hidden role="status">${esc(t("Reconnecting…"))}</div>`); });
  app.innerHTML = `${top}<div class="scroll" id="scroll">${body}</div>${bottom}`;
  fit();
}

function bar(title, opts = {}) {
  const back = opts.back ? `<button class="icon-btn" id="back" aria-label="${esc(t("Back"))}">${icon("back")}</button>` : "";
  const sub = opts.sub ? `<span class="sub" id="sub">${esc(opts.sub)}</span>` : `<span class="sub" id="sub" hidden></span>`;
  return `<header class="top">${back}<div class="titles"><h1 id="title">${esc(title)}</h1>${sub}</div>${opts.right || ""}</header>`;
}

const scroller = () => $("#scroll");
const bottom = () => { const s = scroller(); if (s) s.scrollTop = s.scrollHeight; };
const nearBottom = () => { const s = scroller(); return !s || s.scrollHeight - s.scrollTop - s.clientHeight < 120; };

// ---------------------------------------------------------------- going back: the header's Back, a swipe from the left
// edge, Android's back button. Each screen is a step in the browser's history.
const stack = [];
function go(paint) {
  stack.push(paint);
  history.pushState({ lanterna: stack.length }, "");
  paint();
}
function home(paint) {
  stack.length = 0;
  stack.push(paint);
  history.replaceState({ lanterna: 1 }, "");
  paint();
}
function back() {
  closeSheet();
  if (stack.length > 1) history.back();
}
addEventListener("popstate", () => {
  if ($(".sheet")) { closeSheet(); history.pushState({ lanterna: stack.length }, ""); return; }
  if (stack.length > 1) stack.pop();
  if (stack.length) stack[stack.length - 1]();
});

(() => {
  let x0 = 0, y0 = 0, on = false, dx = 0;
  app.addEventListener("touchstart", e => {
    const p = e.touches[0];
    on = stack.length > 1 && p.clientX < 28 && !$(".sheet");
    x0 = p.clientX; y0 = p.clientY; dx = 0;
  }, { passive: true });
  app.addEventListener("touchmove", e => {
    if (!on) return;
    const p = e.touches[0];
    dx = p.clientX - x0;
    if (Math.abs(p.clientY - y0) > 40 && dx < 30) { on = false; app.style.transform = ""; return; }
    if (dx > 0) app.style.transform = `translateX(${Math.min(dx, innerWidth)}px)`;
  }, { passive: true });
  app.addEventListener("touchend", () => {
    if (!on) return;
    on = false;
    app.classList.add("settle");
    app.style.transform = "";
    setTimeout(() => app.classList.remove("settle"), 200);
    if (dx > 80) back();
  });
})();

// ---------------------------------------------------------------- small things: a note at the bottom, sheets
function toast(text) {
  const el = document.createElement("div");
  el.className = "toast";
  el.setAttribute("role", "status");
  el.textContent = text;
  document.body.append(el);
  setTimeout(() => el.remove(), 2000);
}

function sheet(html) {
  closeSheet();
  const el = document.createElement("div");
  el.className = "sheet";
  el.innerHTML = `<div class="shade" data-close></div><div class="panel" role="dialog" aria-modal="true">${html}</div>`;
  document.body.append(el);
  el.addEventListener("click", e => { if (e.target.closest("[data-close]")) closeSheet(); });
  return $(".panel", el);
}
function closeSheet() {
  for (const el of document.querySelectorAll(".sheet")) el.remove();
}

function ask(question, detail, yes, danger = true) {
  return new Promise(done => {
    const p = sheet(`<p class="q">${esc(question)}</p>${detail ? `<p class="muted small">${esc(detail)}</p>` : ""}
      <div class="row end"><button class="btn ghost" data-close>${esc(t("Cancel"))}</button>
      <button class="btn ${danger ? "danger" : "primary"}" id="yes">${esc(yes)}</button></div>`);
    $("#yes", p).onclick = () => { closeSheet(); done(true); };
    p.parentElement.addEventListener("click", e => { if (e.target.closest("[data-close]")) done(false); });
  });
}

function promptText(title, value, label) {
  return new Promise(done => {
    const p = sheet(`<p class="q">${esc(title)}</p><label class="field-label" for="ask">${esc(label)}</label>
      <input id="ask" class="field" maxlength="80" value="${esc(value)}">
      <div class="row end"><button class="btn ghost" data-close>${esc(t("Cancel"))}</button>
      <button class="btn primary" id="yes">${esc(t("Save"))}</button></div>`);
    const input = $("#ask", p);
    input.focus();
    input.select();
    const ok = () => { const v = input.value.trim(); if (!v) return; closeSheet(); done(v); };
    $("#yes", p).onclick = ok;
    input.addEventListener("keydown", e => { if (e.key === "Enter") ok(); });
    p.parentElement.addEventListener("click", e => { if (e.target.closest("[data-close]")) done(""); });
  });
}

async function copy(text) {
  try { await navigator.clipboard.writeText(text); }
  catch {
    const a = document.createElement("textarea");
    a.value = text; a.setAttribute("readonly", ""); a.style.position = "fixed"; a.style.opacity = "0";
    document.body.append(a); a.select(); document.execCommand("copy"); a.remove();
  }
  toast(t("Copied"));
}

// ---------------------------------------------------------------- pairing
function paintPair(error = "") {
  stack.length = 0;
  screen("", `<section class="pair">
      <img src="icon.svg" alt="" width="72" height="72">
      <h1>Lanterna</h1>
      <p class="muted">${esc(t("Lanterna on the computer: Connectors → Lanterna app on the phone → Turn on."))}</p>
      <label class="field-label" for="code">${esc(t("Type the code from your computer"))}</label>
      <input id="code" class="field mono" autocomplete="one-time-code" autocapitalize="characters" spellcheck="false"
        inputmode="text" maxlength="14" placeholder="ABCDE-FGHJK">
      <p class="err" id="err" role="alert">${esc(error)}</p>
      <button class="btn primary" id="pair">${esc(t("Pair"))}</button>
      <p class="faint small">${esc(t("Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen."))}</p>
      <p class="faint small">${esc(t("The phone app works while the computer is on and Lanterna is running."))}</p>
    </section>`);
  const input = $("#code"), btn = $("#pair");
  input.addEventListener("keydown", e => { if (e.key === "Enter") btn.click(); });
  btn.onclick = () => pair(input.value);
}

function cleanCode(s) {
  const c = String(s || "").replace(/[\s-]+/g, "").toUpperCase();
  return c.length === 10 && [...c].every(x => ALPHA.includes(x)) ? c : "";
}

function deviceName() {
  const ua = navigator.userAgent || "";
  return /iPhone/.test(ua) ? "iPhone" : /iPad/.test(ua) ? "iPad" : /Android/.test(ua) ? "Android" : "Phone";
}

async function pair(typed) {
  const code = cleanCode(typed), btn = $("#pair"), err = $("#err");
  if (!code) { err.textContent = t("Wrong code. Check it on the computer and try again."); return; }
  btn.disabled = true; err.textContent = ""; btn.textContent = t("Looking for your computer…");
  try {
    let base = location.protocol !== "file:" && await ping(location.origin, true) ? location.origin : "";
    if (!base && linkTunnel && await pingSoon(linkTunnel, true)) base = linkTunnel;
    if (!base) {
      const url = await fromNtfy(NTFY, await pairTopic(code));
      base = url && await pingSoon(url, true) ? url : "";
    }
    if (!base) { err.textContent = t("Can't find your computer. Is it on, with Lanterna running and the phone app turned on?"); return; }
    const r = await fetch(base + "/api/pair", { method: "POST", cache: "no-store", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code, name: deviceName() }) });
    const j = await r.json();
    if (!j.ok) {
      err.textContent = t({ expired: "The code has expired. Make a new one on the computer.",
        tries: "Too many wrong codes. Make a new one on the computer." }[j.error] || "Wrong code. Check it on the computer and try again.");
      return;
    }
    Object.assign(S, { base, token: j.token, topic: j.topic, ntfy: j.ntfy });
    save();
    start();
  } catch {
    err.textContent = t("Can't find your computer. Is it on, with Lanterna running and the phone app turned on?");
  } finally {
    btn.disabled = false; btn.textContent = t("Pair");
  }
}

function forgotten() {
  current.sid = "";
  const keepLang = S.lang;
  for (const k of Object.keys(S)) delete S[k];
  S.lang = keepLang; save();
  paintPair(t("This phone was removed on the computer. Pair it again with a new code."));
}

function paintLost() {
  screen("", `<section class="pair"><img src="icon.svg" alt="" width="56" height="56">
    <p class="muted">${esc(t("Can't find your computer. Is it on, with Lanterna running and the phone app turned on?"))}</p>
    <button class="btn primary" id="again">${esc(t("Try again"))}</button>
    <button class="btn ghost small" id="unpair">${esc(t("Unpair this phone"))}</button></section>`);
  $("#again").onclick = start;
  $("#unpair").onclick = unpair;
}

function keepPlace() {
  S.open = current.tid ? { tid: current.tid, title: current.title || "" } : null;
  save();
}

function keepDraft() {
  const box = $("#box");
  if (!box) return;
  S.drafts = S.drafts || {};
  const k = String(current.tid || 0);
  if (box.value.trim()) S.drafts[k] = box.value; else delete S.drafts[k];
  save();
}

function unpair() {
  for (const k of Object.keys(S)) if (k !== "lang") delete S[k];
  save(); paintPair();
}

// ---------------------------------------------------------------- the chats
let searchFor = "";

async function paintChats() {
  current = { tid: 0, sid: "", title: "", text: "", role: "" };
  keepPlace();
  screen(bar(t("Chats"), { right: `<button class="btn primary small with-icon" id="new">${icon("plus", 18)}<span>${esc(t("New chat"))}</span></button>` }),
    `<div class="search"><span class="lead">${icon("search", 18)}</span>
       <input id="find" class="field" type="search" enterkeyhint="search" autocomplete="off" placeholder="${esc(t("Search chats"))}" value="${esc(searchFor)}"></div>
     <ul class="chats" id="list"><li class="faint pad">${esc(t("Lanterna is thinking…"))}</li></ul>
     <footer class="foot">${standalone() ? "" : `<p class="faint small">${esc(t("Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen."))}</p>`}
       <button class="btn ghost small" id="unpair">${esc(t("Unpair this phone"))}</button></footer>`);
  // a new chat gets its number with the first answer: coming back to it (from its memory) opens that one
  $("#new").onclick = () => go(() => paintChat(current.tid, current.title || t("New chat")));
  $("#unpair").onclick = async () => { if (await ask(t("Unpair this phone"), "", t("Unpair this phone"))) unpair(); };
  let wait = 0;
  $("#find").addEventListener("input", e => {
    clearTimeout(wait);
    wait = setTimeout(() => { searchFor = e.target.value.trim(); fillChats(); }, 300);
  });
  await fillChats();
}

async function fillChats() {
  const list = $("#list");
  if (!list) return;
  let rows = [];
  try {
    rows = searchFor.length >= 2 ? (await call("search", { q: searchFor })).threads || [] : (await call("threads")).threads || [];
  } catch { return paintLost(); }
  if (!$("#list")) return;
  $("#list").innerHTML = rows.length ? rows.map(x => `<li><button class="chat-row" data-id="${x.id}">
      <span class="line"><span class="title">${esc(x.title || t("New chat"))}</span><span class="when mono">${esc(when(x.updated))}</span></span>
      ${x.snippet ? `<span class="snip">${esc(x.snippet)}</span>` : ""}</button></li>`).join("")
    : `<li class="faint pad">${esc(searchFor.length >= 2 ? t("Nothing found.") : t("No chats yet."))}</li>`;
  for (const b of app.querySelectorAll(".chat-row")) b.onclick = () => {
    const id = +b.dataset.id, title = $(".title", b).textContent;
    go(() => paintChat(id, title));
  };
}

function when(ts) {
  if (!ts) return "";
  const d = new Date(ts * 1000), now = new Date();
  return d.toDateString() === now.toDateString()
    ? d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" })
    : d.toLocaleDateString(lang, { day: "numeric", month: "short" });
}

function dayName(ts) {
  const d = new Date(ts * 1000), now = new Date(), y = new Date(now);
  y.setDate(now.getDate() - 1);
  if (d.toDateString() === now.toDateString()) return t("Today");
  if (d.toDateString() === y.toDateString()) return t("Yesterday");
  return d.toLocaleDateString(lang, { weekday: "short", day: "numeric", month: "long" });
}

// ---------------------------------------------------------------- one chat
async function roles() {
  if (!ROLES) try { ROLES = (await call("roles")).roles || []; } catch { ROLES = []; }
  return ROLES;
}
const roleName = id => { const r = (ROLES || []).find(x => x.id === id); return r ? `${r.icon} ${r.name}` : ""; };

async function paintChat(tid, title) {
  const same = current.tid === tid && tid;
  if (!same) current = { tid, sid: "", title, text: "", role: "" };
  const right = `<button class="icon-btn" id="memory" aria-label="${esc(t("Chat memory"))}">${icon("memory")}<span class="badge" id="badge" hidden></span></button>
    <button class="icon-btn" id="more" aria-label="${esc(t("More"))}">${icon("dots")}</button>`;
  screen(bar(current.title || title, { back: true, right, sub: roleName(current.role) }), `<div class="msgs" id="msgs"></div>`,
    `<form class="compose" id="compose">
       <div class="chips" id="chips"></div>
       <div class="bar">
         <button type="button" class="icon-btn" id="attach" aria-label="${esc(t("Attach a file"))}">${icon("clip")}</button>
         <textarea id="box" class="field" rows="1" enterkeyhint="send" placeholder="${esc(t("Message Lanterna"))}"></textarea>
         <button class="send" id="send" type="submit" aria-label="${esc(t("Send"))}">${icon("send")}</button>
       </div>
       <input type="file" id="pick" class="hidden-input" multiple tabindex="-1" aria-hidden="true">
     </form>`);
  $("#back").onclick = back;
  $("#memory").onclick = () => current.tid ? go(paintMemory) : toast(t("Write the first message first."));
  $("#more").onclick = chatMenu;
  const box = $("#box");
  const draft = (S.drafts || {})[String(tid || 0)];
  if (draft && !box.value) { box.value = draft; setTimeout(grow, 0); }
  keepPlace();
  box.addEventListener("input", grow);
  box.addEventListener("input", keepDraft);
  box.addEventListener("focus", () => setTimeout(bottom, 300));
  $("#compose").onsubmit = e => { e.preventDefault(); current.sid ? stop() : send(box.value); };
  $("#attach").onclick = () => $("#pick").click();
  $("#pick").onchange = e => { pick([...e.target.files]); e.target.value = ""; };
  paintChips();
  busy(!!current.sid);
  if (!tid) return;
  try {
    const r = await call("messages", { tid });
    if (r.error) { toast(t("This chat is gone.")); return back(); }
    if (current.tid !== tid || !$("#msgs")) return;
    current.title = r.title || current.title;
    current.role = r.role || "";
    $("#title").textContent = current.title || t("New chat");
    await roles();
    showRole();
    setBadge(r.pins || 0);
    paintMessages(r.messages || []);
    for (const c of r.cards || []) addCard(c);
    const resume = r.running && !current.sid;
    if (resume) { current.sid = r.running; current.text = ""; busy(true); }
    if (current.sid) {
      $("#msgs").insertAdjacentHTML("beforeend", `<div class="msg it live">${current.text ? md(current.text) : `<p class="faint">${esc(t("Lanterna is thinking…"))}</p>`}</div>`);
    }
    bottom();
    if (resume) stream(r.running);
  } catch (e) { if (String(e.message) === "server") toast(t("Something went wrong on the computer. Try again.")); else paintLost(); }
}

function grow() {
  const box = $("#box");
  if (!box) return;
  box.style.height = "auto";
  box.style.height = Math.min(box.scrollHeight, 168) + "px";
}

function showRole() {
  const sub = $("#sub");
  if (!sub) return;
  const name = roleName(current.role);
  sub.textContent = name;
  sub.hidden = !name;
}

function setBadge(n) {
  const b = $("#badge");
  if (!b) return;
  b.textContent = n > 9 ? "9+" : String(n);
  b.hidden = !n;
}

function paintMessages(msgs) {
  current.lastAt = msgs.length ? msgs[msgs.length - 1].at || 0 : 0;
  let day = "", html = "";
  msgs.forEach((m, i) => {
    const d = m.at ? new Date(m.at * 1000).toDateString() : day;
    if (m.at && d !== day) { html += `<div class="day"><span>${esc(dayName(m.at))}</span></div>`; day = d; }
    html += bubble(m.role, m.text, i === msgs.length - 1 && m.role === "assistant", m.files, m.at);
  });
  $("#msgs").innerHTML = html;
  wireActs();
  loadShown();
}

function bubble(role, text, last = false, files = [], at = 0) {
  if (role === "user") return `<div class="msg me"><p>${esc(text).replace(/\n/g, "<br>")}</p></div>`;
  return `<div class="msg it" data-text="${esc(text)}">${md(text)}${shownHtml(files, at)}
    <div class="acts"><button class="act" data-copy aria-label="${esc(t("Copy"))}">${icon("copy", 18)}</button>${last
      ? `<button class="act" data-again aria-label="${esc(t("Answer again"))}">${icon("again", 18)}<span>${esc(t("Answer again"))}</span></button>` : ""}</div></div>`;
}

// what an answer showed on the computer (a screenshot, a QR code, the files the coder wrote): pictures inline, files
// as buttons that save them on the phone. They come from the computer by the answer's time and the file's number.
function shownHtml(files, at) {
  if (!files || !files.length || !at) return "";
  return `<div class="shown">${files.map(f => f.image
    ? `<figure><img data-at="${esc(String(at))}" data-n="${f.n}" alt="${esc(f.caption || f.name)}">${f.caption ? `<figcaption>${esc(f.caption)}</figcaption>` : ""}</figure>`
    : `<button class="file" data-at="${esc(String(at))}" data-n="${f.n}">${icon("file", 16)}<span>${esc(f.name)}</span></button>`).join("")}</div>`;
}

function loadShown() {
  for (const img of app.querySelectorAll(".shown img:not([data-asked])")) {
    img.dataset.asked = "1";
    call("shown", { tid: current.tid, at: Number(img.dataset.at), n: Number(img.dataset.n) })
      .then(r => { if (r && r.data) img.src = r.data; else img.closest("figure").remove(); })
      .catch(() => img.closest("figure").remove());
  }
  for (const b of app.querySelectorAll(".shown .file:not([data-wired])")) {
    b.dataset.wired = "1";
    b.onclick = async () => {
      b.disabled = true;
      try {
        const r = await call("shown", { tid: current.tid, at: Number(b.dataset.at), n: Number(b.dataset.n) });
        if (!r || !r.data) { toast(t(r && r.error === "big" ? "This file is too big for the phone." : "This file is no longer on the computer.")); return; }
        const a = document.createElement("a");
        a.href = r.data; a.download = r.name || "file"; document.body.append(a); a.click(); a.remove();
      } catch { toast(t("This file is no longer on the computer.")); } finally { b.disabled = false; }
    };
  }
}

function wireActs() {
  for (const b of app.querySelectorAll("[data-copy]")) b.onclick = () => copy(b.closest(".msg").dataset.text || "");
  for (const b of app.querySelectorAll("[data-again]")) b.onclick = again;
}

// an answer that broke off ends mid-word: a half-written "**" or a lone list mark on its last line goes
function cutTail(s) {
  const lines = String(s || "").trimEnd().split("\n");
  let last = lines.pop() || "";
  if ((last.match(/\*\*/g) || []).length % 2) last = last.replace(/\*\*(?!.*\*\*)/, "");
  if (/^\s*([-*#>]|\d+\.)?\s*$/.test(last)) last = "";
  return [...lines, last].join("\n").trimEnd();
}

function md(s) {
  return String(s || "").split("```").map((p, i) => i % 2
    ? `<pre><code>${esc(p.replace(/^[^\n]*\n/, ""))}</code></pre>` : inline(p)).join("");
}

// text outside code: tables (| a | b |) as tables, the rest as paragraphs
function inline(p) {
  const blocks = [];
  let rows = [], text = [];
  const endText = () => { if (text.length) blocks.push({ text: text.join("\n") }); text = []; };
  const endRows = () => { if (rows.length) blocks.push({ rows }); rows = []; };
  for (const line of p.split("\n")) {
    if (/^\s*\|.*\|\s*$/.test(line)) {
      endText();
      if (!/^\s*\|[\s:|-]+\|\s*$/.test(line)) rows.push(line.trim().slice(1, -1).split("|").map(c => c.trim()));
    } else { endRows(); text.push(line); }
  }
  endText(); endRows();
  return blocks.map(b => b.rows ? table(b.rows) : paras(b.text)).join("");
}

function span(s) {
  const link = (u, label) => `<a href="${u}" target="_blank" rel="noopener noreferrer">${label}</a>`;
  return esc(s)
    .replace(/`([^`\n]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*\n]+)\*\*/g, "<b>$1</b>")
    .replace(/\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)/g, (_, a, u) => link(u, a))
    .replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, (_, pre, u) => pre + link(u, u));
}

function paras(s) {
  const h = span(s).replace(/^#{1,6} (.+)$/gm, "<b>$1</b>").replace(/^[-*] (.+)$/gm, "• $1");
  return h.split(/\n{2,}/).filter(x => x.trim()).map(x => `<p>${x.trim().replace(/\n/g, "<br>")}</p>`).join("");
}

function table(rows) {
  const [head, ...body] = rows;
  return `<div class="tbl"><table><thead><tr>${head.map(c => `<th>${span(c)}</th>`).join("")}</tr></thead>
    <tbody>${body.map(r => `<tr>${r.map(c => `<td>${span(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

// ---------------------------------------------------------------- attached files: photos are made smaller on the phone
function b64(blob) {
  return new Promise((ok, no) => {
    const r = new FileReader();
    r.onload = () => ok(String(r.result).split(",")[1] || "");
    r.onerror = () => no(r.error);
    r.readAsDataURL(blob);
  });
}

function shrink(file, side = 1600) {
  return new Promise((ok, no) => {
    const url = URL.createObjectURL(file), img = new Image();
    img.onload = () => {
      const k = Math.min(1, side / Math.max(img.naturalWidth, img.naturalHeight));
      const c = document.createElement("canvas");
      c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
      c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
      URL.revokeObjectURL(url);
      ok(c.toDataURL("image/jpeg", 0.85));
    };
    img.onerror = () => { URL.revokeObjectURL(url); no(new Error("image")); };
    img.src = url;
  });
}

async function readPicked(f) {
  if (/^image\/(jpeg|png|webp|heic|heif)/.test(f.type)) {
    try {
      const url = await shrink(f);
      return { name: (f.name || "photo").replace(/\.[^.]+$/, "") + ".jpg", data: url.split(",")[1], thumb: url };
    } catch { /* sent as it is */ }
  }
  if (f.size > MAX_FILE) throw new Error("big");
  return { name: f.name || "file", data: await b64(f) };
}

async function pick(files) {
  for (const f of files) {
    if (attached.length >= MAX_FILES) break;
    try { attached.push(await readPicked(f)); } catch { toast(t("The file is too big (up to 8 MB).")); }
  }
  paintChips();
}

function paintChips() {
  const el = $("#chips");
  if (!el) return;
  el.innerHTML = attached.map((f, i) => `<span class="chip"><button type="button" class="look" data-look="${i}" aria-label="${esc(t("Look at it before sending"))}: ${esc(f.name)}">${f.thumb ? `<img src="${f.thumb}" alt="">` : icon("file", 16)}
    <span class="name">${esc(f.name)}</span>${f.orig ? `<em>${esc(t("changed"))}</em>` : ""}</button><button type="button" class="x" data-drop="${i}" aria-label="${esc(t("Remove"))}">${icon("x", 14)}</button></span>`).join("");
  for (const b of el.querySelectorAll("[data-drop]")) b.onclick = () => { attached.splice(+b.dataset.drop, 1); paintChips(); };
  for (const b of el.querySelectorAll("[data-look]")) b.onclick = () => lookAt(attached[+b.dataset.look]);
}

// a look at a picked file: a photo big, a text file to change before it goes
const TEXT_NAME = /\.(txt|md|csv|tsv|json|xml|html?|py|js|ts|java|c|cpp|h|cs|go|rs|rb|php|sh|ps1|bat|ya?ml|toml|ini|cfg|log|sql|css|tex|srt)$/i;
function fromB64(b64) { const s = atob(b64 || ""); const u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; }
function toB64(u) { let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); }
function asText(f) {                        // the file's text, or null when it isn't one (or too long to change here)
  if (f.thumb || f.data.length > 2 * 1024 * 1024) return null;
  const u = fromB64(f.data);
  if (!TEXT_NAME.test(f.name) && u.subarray(0, 4096).includes(0)) return null;
  try { return new TextDecoder("utf-8", { fatal: true }).decode(u); }
  catch { try { return new TextDecoder("windows-1251").decode(u); } catch { return null; } }
}

function lookAt(f) {
  if (!f) return;
  const text = asText(f);
  const p = sheet(`<p class="q">${esc(f.name)}</p>
    ${f.thumb ? `<img class="look-img" src="${f.thumb}" alt="">`
      : text !== null ? `<textarea class="field ftext look-text" id="look-text" spellcheck="false" aria-label="${esc(f.name)}"></textarea>`
      : `<p class="muted small">${esc(t("There is no preview for this kind of file."))}</p>`}
    <div class="row end"><button class="btn ghost small danger-text" id="look-drop">${esc(t("Remove"))}</button><span class="grow"></span>
      ${text !== null ? `<button class="btn ghost small" data-close>${esc(t("Cancel"))}</button><button class="btn primary small" id="look-save" disabled>${esc(t("Save"))}</button>` : ""}</div>`);
  p.classList.add("look");
  $("#look-drop", p).onclick = () => { const i = attached.indexOf(f); if (i >= 0) attached.splice(i, 1); paintChips(); closeSheet(); };
  if (text === null) return;
  const box = $("#look-text", p), save = $("#look-save", p);
  box.value = text;
  box.oninput = () => { save.disabled = box.value === text; };
  save.onclick = () => {
    if (!f.orig) f.orig = f.data;
    f.data = toB64(new TextEncoder().encode(box.value));
    paintChips(); closeSheet(); toast(t("Saved"));
  };
}

// ---------------------------------------------------------------- sending, the answer coming in, Stop, Again
function busy(on) {
  const b = $("#send");
  if (!b) return;
  b.innerHTML = icon(on ? "stop" : "send");
  b.classList.toggle("stopping", on);
  b.setAttribute("aria-label", t(on ? "Stop" : "Send"));
}

async function send(text) {
  text = text.trim();
  const files = attached.slice();
  if ((!text && !files.length) || current.sid) return;
  const box = $("#box"), msgs = $("#msgs");
  box.value = ""; grow();
  attached = []; paintChips();
  for (const b of app.querySelectorAll("[data-again]")) b.remove();
  const shown = [text, ...files.map(f => "📎 " + f.name)].filter(Boolean).join("\n");
  msgs.insertAdjacentHTML("beforeend", bubble("user", shown));
  const mine = msgs.lastElementChild;
  if (S.drafts) { delete S.drafts[String(current.tid || 0)]; save(); }
  const up = files.length ? {} : null;           // files: how much went out, and Cancel while they go
  const ok = await answer({ tid: current.tid, text, files: files.map(f => ({ name: f.name, data: f.data })), rid: rid() },
    files.length ? 120000 : 30000, up);
  if (up && up.cancelled && mine) mine.remove();
  if (!ok && $("#box") && !$("#box").value) { $("#box").value = text; grow(); attached = files; paintChips(); }
}

let sending = false;                       // a tap on Send or Answer again is on its way: a second one waits

async function again() {
  if (current.sid || sending || !current.tid) return;
  const last = [...app.querySelectorAll(".msg.it")].pop();
  if (last) last.remove();
  await answer({ tid: current.tid, again: true, last: current.lastAt || 0, rid: rid() });
}

// true when the answer started (or one already running in that chat is shown instead)
async function answer(args, wait = 30000, up = null) {
  if (sending) return false;
  sending = true;
  $("#msgs").insertAdjacentHTML("beforeend", `<div class="msg it live"><p class="faint">${esc(t("Lanterna is thinking…"))}</p></div>`);
  if (up) sendingFiles($(".live"), up);
  bottom();
  let r;
  try { r = await call("send", args, wait, up); }
  catch (e) {
    sending = false;
    if (e.message === "cancel") { const l = $(".live"); if (l) l.remove(); toast(t("Not sent.")); return false; }
    answerFailed(e.message === "server" ? t("Something went wrong on the computer. Try again.") : t("Connection lost. The answer goes on on the computer: open the chat again in a moment."), args); return false; }
  sending = false;
  if (r.error === "busy" || r.error === "stale") {
    // another answer is being written in this chat, or the chat changed on the computer: show it as it is now
    toast(t(r.error === "busy" ? "Lanterna is still answering in this chat." : "The chat changed on the computer. Here it is as it is now."));
    if (r.tid) { current.tid = r.tid; await paintChat(r.tid, current.title); }
    return false;
  }
  if (r.error) { answerFailed(r.message || r.error, args); return false; }
  current.tid = r.tid; current.sid = r.stream; current.text = "";
  keepPlace();
  busy(true);
  stream(r.stream);
  return true;
}

// while attached files go out: how much of them, and Cancel; once all of it is there, the answer is on its way
function sendingFiles(live, up) {
  if (!live) return;
  live.innerHTML = `<p class="faint" data-up>${esc(t("Sending files… {p}%", { p: 0 }))}</p>
    <div class="acts"><button class="act" data-cancel>${icon("x", 18)}<span>${esc(t("Cancel"))}</span></button></div>`;
  $("[data-cancel]", live).onclick = () => (up.cancel ? up.cancel() : (up.cancelled = true));
  up.progress = f => {
    if (!live.isConnected) return;
    if (f >= 1) { live.innerHTML = `<p class="faint">${esc(t("Lanterna is thinking…"))}</p>`; up.progress = null; return; }
    const p = $("[data-up]", live);
    if (p) p.textContent = t("Sending files… {p}%", { p: Math.floor(f * 100) });
  };
}

// the answer couldn't be written: what was written stays, the reason under it, and Retry
function answerFailed(why, args) {
  const live = $(".live");
  if (live) {
    live.classList.remove("live");
    const text = current.text;
    live.dataset.text = text || "";
    live.innerHTML = `${text ? md(cutTail(text)) : ""}<p class="err">${esc(why || t("The answer stopped here."))}</p>
      <div class="acts"><button class="act" data-retry>${icon("again", 18)}<span>${esc(t("Retry"))}</span></button></div>`;
    const b = $("[data-retry]", live);
    if (b) b.onclick = () => { live.remove(); current.tid ? answer({ tid: current.tid, again: true, last: 0, rid: rid() }) : null; };
  }
  current.sid = "";
  busy(false);
}

async function stream(sid) {
  let offset = 0, misses = 0;
  const seen = new Set();
  while (current.sid === sid) {
    let p;
    try { p = await call("poll", { sid, offset }); misses = 0; }
    catch {
      // the computer away a moment: keep asking a while (the answer goes on there), then say so
      if (++misses > 12) return answerFailed(t("Connection lost. The answer goes on on the computer: open the chat again in a moment."));
      await sleep(Math.min(1000 * misses, 5000)); continue;
    }
    if (current.sid !== sid) break;
    if (p.kind === "gone") {
      // the answer finished while this phone wasn't listening (it slept): the chat as it is now has it
      current.sid = ""; busy(false);
      if (current.tid) await paintChat(current.tid, current.title);
      return;
    }
    if (p.replace) current.text = p.text || "";
    else if (p.text) current.text += p.text;
    if (typeof p.offset === "number") offset = p.offset;
    if (typeof p.final === "string") current.text = p.final;
    const live = $(".live"), follow = nearBottom();
    if (live && current.text) live.innerHTML = md(current.text);
    for (const c of p.cards || []) if (!seen.has(c.id) && c.state === "pending") { seen.add(c.id); addCard(c); }
    if (p.done) {
      if (p.error) return answerFailed(p.error);
      for (const b of app.querySelectorAll("[data-again]")) b.remove();
      if (live) live.outerHTML = bubble("assistant", current.text, true);
      wireActs();
      call("messages", { tid: current.tid }).then(m => {      // the time of the newest message, for Answer again
        const ms = (m.messages || []); if (ms.length && current.tid) current.lastAt = ms[ms.length - 1].at || 0;
        const last = ms[ms.length - 1], el = [...app.querySelectorAll(".msg.it")].pop();
        if (last && last.role === "assistant" && last.files && el && !el.querySelector(".shown")) {
          el.querySelector(".acts").insertAdjacentHTML("beforebegin", shownHtml(last.files, last.at));
          loadShown();                                       // what it showed, now that the answer is saved
        }
      }).catch(() => {});
      break;
    }
    if (follow) bottom();
    await sleep(400);
  }
  current.sid = "";
  busy(false);
  if (nearBottom()) bottom();
}

async function stop() {
  const sid = current.sid;
  if (sid) try { await call("stop", { sid }); } catch { /* it ends by itself */ }
}

function addCard(c) {
  const msgs = $("#msgs");
  if (!msgs || $(`[data-card="${CSS.escape(c.id)}"]`)) return;
  // the same facts as the computer's card: who gets it, which files, the command, the text (all as plain text)
  const facts = (c.facts || []).map(x => `<div class="fact">${esc(x)}</div>`).join("");
  const files = (c.files || []).length ? `<div class="fact">${esc((c.files || []).join(", "))}${c.count > c.files.length ? " " + esc(t("And {n} more.", { n: c.count - c.files.length })) : ""}</div>` : "";
  const prev = c.preview ? `<pre class="prev">${esc(c.preview)}${c.more ? "\n…" : ""}</pre>` : "";
  const why = (c.why || []).map(w => `<div class="fact warn">⚠ ${esc(t(w))}</div>`).join("");   // why it asks every time
  msgs.insertAdjacentHTML("beforeend", `<div class="card" data-card="${esc(c.id)}"><p>${esc(c.title)}</p>${facts}${files}${why}${prev}
    <div class="row end"><button class="btn ghost small" data-no>${esc(t("Cancel"))}</button>
    <button class="btn primary small" data-yes>${esc(t("Confirm"))}</button></div></div>`);
  const el = msgs.lastElementChild;
  const reply = async yes => {
    for (const b of el.querySelectorAll("button")) b.disabled = true;
    try {
      const r = await call(yes ? "confirm" : "cancel", { id: c.id });
      const word = r.state === "done" ? t("Done") : r.state === "cancelled" ? t("Cancelled") : t("Something went wrong on the computer. Try again.");
      $(".row", el).outerHTML = `<p class="state ${r.state === "done" ? "ok" : ""}">${esc(word)}${r.text ? " · " + esc(r.text) : ""}</p>`;
    } catch { for (const b of el.querySelectorAll("button")) b.disabled = false; }
  };
  $("[data-yes]", el).onclick = () => reply(true);
  $("[data-no]", el).onclick = () => reply(false);
  bottom();
}

// ---------------------------------------------------------------- the chat's menu: memory, role, name, delete
function chatMenu() {
  if (!current.tid) return toast(t("Write the first message first."));
  const p = sheet(`<p class="q">${esc(current.title || t("New chat"))}</p>
    <button class="menu-item" data-act="memory">${icon("memory")}<span>${esc(t("Chat memory"))}</span></button>
    <button class="menu-item" data-act="role">${icon("role")}<span>${esc(t("Role"))}</span><span class="val">${esc(roleName(current.role) || t("No role"))}</span></button>
    <button class="menu-item" data-act="rename">${icon("pen")}<span>${esc(t("Rename chat"))}</span></button>
    <button class="menu-item danger" data-act="delete">${icon("trash")}<span>${esc(t("Delete chat"))}</span></button>
    <button class="btn ghost wide" data-close>${esc(t("Cancel"))}</button>`);
  for (const b of p.querySelectorAll("[data-act]")) b.onclick = () => {
    closeSheet();
    ({ memory: () => go(paintMemory), role: rolePicker, rename: renameChat, delete: deleteChat })[b.dataset.act]();
  };
}

async function rolePicker() {
  const list = await roles();
  const row = (id, label) => `<button class="menu-item${current.role === id ? " on" : ""}" data-role="${esc(id)}" role="menuitemradio" aria-checked="${current.role === id}">
    <span>${esc(label)}</span>${current.role === id ? `<span class="val">✓</span>` : ""}</button>`;
  const p = sheet(`<p class="q">${esc(t("Role"))}</p><div class="menu-list">${row("", t("No role"))}${list.map(r => row(r.id, `${r.icon} ${r.name}`)).join("")}</div>
    <button class="btn ghost wide" data-close>${esc(t("Cancel"))}</button>`);
  for (const b of p.querySelectorAll("[data-role]")) b.onclick = async () => {
    closeSheet();
    try {
      const r = await call("set_role", { tid: current.tid, role: b.dataset.role });
      if (r.ok) { current.role = r.role || ""; showRole(); toast(t("Saved")); }
    } catch { toast(t("Couldn't save. Try again.")); }
  };
}

async function renameChat() {
  const name = await promptText(t("Rename chat"), current.title, t("Chat name"));
  if (!name || name === current.title) return;
  try {
    if ((await call("rename", { tid: current.tid, title: name })).ok) {
      current.title = name;
      if ($("#title")) $("#title").textContent = name;
      toast(t("Saved"));
    }
  } catch { toast(t("Couldn't save. Try again.")); }
}

async function deleteChat() {
  if (!await ask(t("Delete this chat?"), t("It will be deleted on the computer too."), t("Delete"))) return;
  try {
    if ((await call("delete", { tid: current.tid })).ok) { current.tid = 0; back(); }
  } catch { toast(t("Couldn't save. Try again.")); }
}

// ---------------------------------------------------------------- the chat's memory: notes and files Lanterna sees
// with every message (it keeps them up to date itself; the user can change them too)
let memory = { notes: "", files: [], limits: {} };

function pinError(r) {
  return t({ too_long: "It's too long: up to {n} characters.", exists: "A file with this name is already here.",
    not_text: "Only text files, documents and PDFs can be kept here.", too_many: "There can be up to {n} files here.",
    too_big: "The file is too big (up to 8 MB)." }[r.error] || "Couldn't save. Try again.", { n: r.limit || "" });
}

async function paintMemory() {
  screen(bar(t("Chat memory"), { back: true, sub: current.title }),
    `<section class="block"><h2>${esc(t("Notes"))}</h2>
       <p class="faint small">${esc(t("Lanterna keeps here what this chat must not forget: where you are, goals, decisions. It sees this with every message, and you can change it."))}</p>
       <textarea id="notes" class="field notes" rows="7"></textarea>
       <div class="row end"><span class="state" id="nstate" role="status"></span><button class="btn primary small" id="nsave" disabled>${esc(t("Save"))}</button></div></section>
     <section class="block"><h2>${esc(t("Files"))}</h2>
       <p class="faint small">${esc(t("Records Lanterna sees with every message, like a training diary or a plan."))}</p>
       <ul class="files" id="files"><li class="faint">${esc(t("Lanterna is thinking…"))}</li></ul>
       <div class="row"><button class="btn ghost small with-icon" id="fnew">${icon("plus", 18)}<span>${esc(t("New file"))}</span></button>
         <button class="btn ghost small with-icon" id="fadd">${icon("clip", 18)}<span>${esc(t("Add from the phone"))}</span></button></div>
       <input type="file" id="fpick" class="hidden-input" accept=".txt,.md,.csv,.json,.pdf,.docx,.odt,.xlsx,text/*" tabindex="-1" aria-hidden="true"></section>`);
  $("#back").onclick = back;
  try { memory = await call("pins", { tid: current.tid }); } catch { return paintLost(); }
  const notes = $("#notes"), nsave = $("#nsave");
  if (!notes) return;
  notes.value = memory.notes || "";
  notes.maxLength = (memory.limits && memory.limits.notes) || 4000;
  notes.addEventListener("input", () => { nsave.disabled = notes.value === (memory.notes || ""); $("#nstate").textContent = ""; });
  nsave.onclick = async () => {
    nsave.disabled = true;
    try {
      const r = await call("pin_notes", { tid: current.tid, notes: notes.value });
      if (!r.ok) { $("#nstate").textContent = pinError(r); nsave.disabled = false; return; }
      memory = { ...memory, ...r };
      $("#nstate").textContent = t("Saved");
    } catch { $("#nstate").textContent = t("Couldn't save. Try again."); nsave.disabled = false; }
  };
  paintFiles();
  $("#fnew").onclick = () => go(() => paintFile(""));
  $("#fadd").onclick = () => $("#fpick").click();
  $("#fpick").onchange = async e => {
    const f = e.target.files[0];
    e.target.value = "";
    if (!f) return;
    if (f.size > MAX_FILE) return toast(t("The file is too big (up to 8 MB)."));
    try {
      const r = await call("pin_upload", { tid: current.tid, file: { name: f.name, data: await b64(f) } });
      if (!r.ok) return toast(pinError(r));
      memory = { ...memory, ...r };
      paintFiles();
      toast(t("Saved"));
    } catch { toast(t("Couldn't save. Try again.")); }
  };
}

function paintFiles() {
  const el = $("#files");
  if (!el) return;
  const files = memory.files || [];
  el.innerHTML = files.length ? files.map((f, i) => `<li><button class="file-row" data-i="${i}">${icon("file")}
      <span class="name">${esc(f.name)}</span><span class="when mono">${esc(when(f.at))}</span></button></li>`).join("")
    : `<li class="faint small">${esc(t("No files yet."))}</li>`;
  for (const b of el.querySelectorAll(".file-row")) b.onclick = () => {
    const name = files[+b.dataset.i].name;
    go(() => paintFile(name));
  };
}

function paintFile(name) {
  const f = (memory.files || []).find(x => x.name === name) || { name: "", text: "" };
  screen(bar(name || t("New file"), { back: true, sub: current.title }),
    `<section class="block grow-block"><label class="field-label" for="fname">${esc(t("File name"))}</label>
       <input id="fname" class="field" maxlength="60" value="${esc(f.name)}">
       <textarea id="ftext" class="field ftext" spellcheck="true"></textarea>
       <div class="row"><span class="state" id="fstate" role="status"></span><span class="grow"></span>
         ${name ? `<button class="btn ghost small danger-text" id="fdel">${esc(t("Delete"))}</button>` : ""}
         <button class="btn primary small" id="fsave">${esc(t("Save"))}</button></div></section>`);
  $("#back").onclick = back;
  const text = $("#ftext");
  text.value = f.text || "";
  text.maxLength = (memory.limits && memory.limits.text) || 60000;
  $("#fsave").onclick = async () => {
    const newName = $("#fname").value.trim();
    if (!newName) { $("#fstate").textContent = t("File name"); $("#fname").focus(); return; }
    try {
      const r = await call("pin_file", { tid: current.tid, name: newName, text: text.value, old: name });
      if (!r.ok) { $("#fstate").textContent = pinError(r); return; }
      memory = { ...memory, ...r };
      toast(t("Saved"));
      back();
    } catch { $("#fstate").textContent = t("Couldn't save. Try again."); }
  };
  const del = $("#fdel");
  if (del) del.onclick = async () => {
    if (!await ask(t("Delete this file?"), name, t("Delete"))) return;
    try {
      const r = await call("pin_delete", { tid: current.tid, name });
      if (r.ok) { memory = { ...memory, ...r }; back(); }
    } catch { toast(t("Couldn't save. Try again.")); }
  };
}

// ---------------------------------------------------------------- start
async function start() {
  if (!S.token) {
    paintPair();
    const code = cleanCode(linkCode);
    linkCode = "";
    if (code) { $("#code").value = code; pair(code); }
    return;
  }
  screen("", `<section class="pair"><img src="icon.svg" alt="" width="56" height="56"><p class="muted">${esc(t("Looking for your computer…"))}</p></section>`);
  if (!await findComputer()) return paintLost();
  try {
    const h = await call("hello");
    if (h.lang && h.lang !== lang) { lang = S.lang = h.lang; save(); document.documentElement.lang = lang; }
  } catch (e) { if (S.token) paintLost(); return; }
  const open = S.open;
  home(paintChats);
  if (open && open.tid) go(() => paintChat(open.tid, open.title));    // where it was before a reload
}

if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
// back on the screen: the phone may have slept, the computer may have a new address; catch up quietly
let lastHidden = 0;
async function catchUp() {
  if (!S.token || sending || Date.now() - lastHidden < 3000) return;
  if (!await ping(S.base) && !await refind()) return;
  if (current.sid) return;                             // the answer's own loop asks again
  if (current.tid && $("#msgs") && !$(".sheet")) paintChat(current.tid, current.title);
  else if (!current.tid && $(".chats")) fillChats();
}
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden") { lastHidden = Date.now(); keepDraft(); }
  else catchUp();
});
window.addEventListener("pageshow", e => { if (e.persisted) catchUp(); });
if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
fit();
loadStrings().then(start);
