// Lanterna on the phone: chats with Lanterna on the computer (phoneapp.py on the computer).
// The computer's address changes each time its tunnel starts; the app finds it again in a secret ntfy topic.
"use strict";

const NTFY = "https://ntfy.sh";
const ALPHA = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
const TUNNEL = /^https:\/\/[a-z0-9-]+\.trycloudflare\.com$/;
const KEY = "lanterna-app";

const S = (() => { try { return JSON.parse(localStorage.getItem(KEY) || "{}"); } catch { return {}; } })();
const save = () => localStorage.setItem(KEY, JSON.stringify(S));
let STR = {}, lang = S.lang || (navigator.language || "en").slice(0, 2).toLowerCase();
let current = { tid: 0, sid: "", title: "" };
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

// ---------------------------------------------------------------- finding the computer
async function ping(base) {
  if (!base) return false;
  try {
    const r = await fetch(base + "/api/ping", { cache: "no-store", signal: timeout(6000) });
    return r.ok && (await r.json()).lanterna === 1;
  } catch { return false; }
}

// a tunnel just made can take a few seconds before its name is known everywhere
async function pingSoon(base) {
  for (let i = 0; i < 3; i++) {
    if (await ping(base)) return true;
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

async function call(name, args = {}) {
  const r = await fetch(S.base + "/api/" + name, {
    method: "POST", cache: "no-store", body: JSON.stringify(args),
    headers: { "Authorization": "Bearer " + S.token, "Content-Type": "application/json" }
  });
  if (r.status === 401) { forgotten(); throw new Error("token"); }
  if (!r.ok) throw new Error("HTTP " + r.status);
  return r.json();
}

// ---------------------------------------------------------------- screens
function screen(html) {
  app.innerHTML = html;
  window.scrollTo(0, 0);
}

function head(title, back) {
  return `<header class="top">${back ? `<button class="icon-btn" id="back" aria-label="${esc(t("Back"))}">
      <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button>` : ""}
    <h1>${esc(title)}</h1><span class="grow"></span>${back ? "" : `<button class="btn primary small" id="new">${esc(t("New chat"))}</button>`}</header>`;
}

function paintPair(error = "") {
  screen(`<section class="pair">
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
    let base = location.protocol !== "file:" && await ping(location.origin) ? location.origin : "";
    if (!base && linkTunnel && await pingSoon(linkTunnel)) base = linkTunnel;
    if (!base) {
      const url = await fromNtfy(NTFY, await pairTopic(code));
      base = url && await pingSoon(url) ? url : "";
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
  const keepLang = S.lang;
  for (const k of Object.keys(S)) delete S[k];
  S.lang = keepLang; save();
  paintPair(t("This phone was removed on the computer. Pair it again with a new code."));
}

function paintLost() {
  screen(`<section class="pair"><img src="icon.svg" alt="" width="56" height="56">
    <p class="muted">${esc(t("Can't find your computer. Is it on, with Lanterna running and the phone app turned on?"))}</p>
    <button class="btn primary" id="again">${esc(t("Try again"))}</button>
    <button class="btn ghost small" id="unpair">${esc(t("Unpair this phone"))}</button></section>`);
  $("#again").onclick = start;
  $("#unpair").onclick = unpair;
}

function unpair() {
  for (const k of Object.keys(S)) if (k !== "lang") delete S[k];
  save(); paintPair();
}

async function paintChats() {
  current = { tid: 0, sid: "", title: "" };
  screen(head(t("Chats")) + `<ul class="chats" id="list"><li class="faint">${esc(t("Lanterna is thinking…"))}</li></ul>
    <footer class="foot">${standalone() ? "" : `<p class="faint small">${esc(t("Add it to the home screen: in Safari, Share → Add to Home Screen; in Chrome, ⋮ → Add to Home screen."))}</p>`}
      <button class="btn ghost small" id="unpair">${esc(t("Unpair this phone"))}</button></footer>`);
  $("#new").onclick = () => openChat(0, t("New chat"));
  $("#unpair").onclick = unpair;
  let list = [];
  try { list = (await call("threads")).threads || []; } catch { return paintLost(); }
  $("#list").innerHTML = list.length ? list.map(x => `<li><button class="chat-row" data-id="${x.id}">
      <span class="title">${esc(x.title || t("New chat"))}</span><span class="when mono">${esc(when(x.updated))}</span></button></li>`).join("")
    : `<li class="faint">${esc(t("No chats yet."))}</li>`;
  for (const b of app.querySelectorAll(".chat-row")) b.onclick = () => openChat(+b.dataset.id, $(".title", b).textContent);
}

function when(ts) {
  if (!ts) return "";
  const d = new Date(ts * 1000), now = new Date();
  return d.toDateString() === now.toDateString()
    ? d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" })
    : d.toLocaleDateString(lang, { day: "numeric", month: "short" });
}

// ---------------------------------------------------------------- one chat
async function openChat(tid, title) {
  current = { tid, sid: "", title };
  screen(head(title, true) + `<div class="msgs" id="msgs"></div>
    <form class="compose" id="compose"><textarea id="box" class="field" rows="1" placeholder="${esc(t("Message Lanterna"))}"></textarea>
      <button class="btn primary" id="send" type="submit">${esc(t("Send"))}</button></form>`);
  $("#back").onclick = paintChats;
  const box = $("#box");
  box.addEventListener("input", () => { box.style.height = "auto"; box.style.height = Math.min(box.scrollHeight, 160) + "px"; });
  $("#compose").onsubmit = e => { e.preventDefault(); current.sid ? stop() : send(box.value); };
  if (!tid) return;
  try {
    const r = await call("messages", { tid });
    $("#msgs").innerHTML = (r.messages || []).map(m => bubble(m.role, m.text)).join("");
    for (const c of r.cards || []) addCard(c);
    bottom();
  } catch { paintLost(); }
}

function bubble(role, text) {
  return `<div class="msg ${role === "user" ? "me" : "it"}">${role === "user" ? `<p>${esc(text).replace(/\n/g, "<br>")}</p>` : md(text)}</div>`;
}

function bottom() {
  window.scrollTo(0, document.body.scrollHeight);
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

async function send(text) {
  text = text.trim();
  if (!text || current.sid) return;
  const box = $("#box"), msgs = $("#msgs");
  box.value = ""; box.style.height = "auto";
  msgs.insertAdjacentHTML("beforeend", bubble("user", text));
  msgs.insertAdjacentHTML("beforeend", `<div class="msg it live"><p class="faint">${esc(t("Lanterna is thinking…"))}</p></div>`);
  bottom();
  let r;
  try { r = await call("send", { tid: current.tid, text }); } catch { return answerFailed("?"); }
  if (r.error) return answerFailed(r.error);
  current.tid = r.tid; current.sid = r.stream;
  $("#send").textContent = t("Stop");
  await stream(r.stream);
}

function answerFailed(error) {
  const live = $(".live");
  if (live) { live.classList.remove("live"); live.innerHTML = `<p class="err">${esc(t("Lanterna couldn't answer: {error}", { error }))}</p>`; }
  current.sid = "";
  const b = $("#send");
  if (b) b.textContent = t("Send");
}

async function stream(sid) {
  let offset = 0, text = "", misses = 0;
  const seen = new Set();
  while (current.sid === sid) {
    let p;
    try { p = await call("poll", { sid, offset }); misses = 0; } catch { if (++misses > 10) return answerFailed("?"); await sleep(1500); continue; }
    if (p.replace) text = p.text || "";
    else if (p.text) text += p.text;
    if (typeof p.offset === "number") offset = p.offset;
    if (typeof p.final === "string") text = p.final;
    const live = $(".live");
    if (live && text) live.innerHTML = md(text);
    for (const c of p.cards || []) if (!seen.has(c.id) && c.state === "pending") { seen.add(c.id); addCard(c); }
    if (p.done) {
      if (live) live.classList.remove("live");
      if (p.error && !text) return answerFailed(p.error);
      break;
    }
    bottom();
    await sleep(400);
  }
  current.sid = "";
  const b = $("#send");
  if (b) b.textContent = t("Send");
  bottom();
}

async function stop() {
  const sid = current.sid;
  if (sid) try { await call("stop", { sid }); } catch { /* it ends by itself */ }
}

function addCard(c) {
  const msgs = $("#msgs");
  if (!msgs || $(`[data-card="${CSS.escape(c.id)}"]`)) return;
  msgs.insertAdjacentHTML("beforeend", `<div class="card" data-card="${esc(c.id)}"><p>${esc(c.title)}</p>
    <div class="row"><button class="btn ghost small" data-no>${esc(t("Cancel"))}</button>
    <button class="btn primary small" data-yes>${esc(t("Confirm"))}</button></div></div>`);
  const el = msgs.lastElementChild;
  const answer = async yes => {
    for (const b of el.querySelectorAll("button")) b.disabled = true;
    try {
      const r = await call(yes ? "confirm" : "cancel", { id: c.id });
      const word = r.state === "done" ? t("Done") : r.state === "cancelled" ? t("Cancelled") : r.state;
      $(".row", el).outerHTML = `<p class="state ${r.state === "done" ? "ok" : ""}">${esc(word)}${r.text ? " · " + esc(r.text) : ""}</p>`;
    } catch { for (const b of el.querySelectorAll("button")) b.disabled = false; }
  };
  $("[data-yes]", el).onclick = () => answer(true);
  $("[data-no]", el).onclick = () => answer(false);
  bottom();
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
  screen(`<section class="pair"><img src="icon.svg" alt="" width="56" height="56"><p class="muted">${esc(t("Looking for your computer…"))}</p></section>`);
  if (!await findComputer()) return paintLost();
  try {
    const h = await call("hello");
    if (h.lang && h.lang !== lang) { lang = S.lang = h.lang; save(); document.documentElement.lang = lang; }
  } catch { return; }
  paintChats();
}

if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "visible" && S.token && !current.sid && !current.tid && $(".chats")) paintChats();
});
loadStrings().then(start);
