// The app's own files stay on the phone, so the icon opens even when the address of the computer has changed
// (each start of the tunnel gives a new one). Talking to the computer (/api/) never goes through this cache.
const CACHE = "lanterna-app-1";
const FILES = ["./", "index.html", "app.js", "style.css", "manifest.webmanifest", "icon.svg", "icon-192.png",
  "icon-512.png", "apple-touch-icon.png", "strings.json"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function late(ms) {
  return new Promise((_, no) => setTimeout(() => no(new Error("slow")), ms));
}

self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== self.location.origin || u.pathname.includes("/api/")) return;
  // the newest files while the computer answers; the kept ones when it doesn't (an old address answers with an
  // error page, or not at all)
  e.respondWith(Promise.race([fetch(e.request), late(4000)]).then(r => {
    if (!r.ok) throw new Error(String(r.status));
    const copy = r.clone();
    caches.open(CACHE).then(c => c.put(e.request, copy));
    return r;
  }).catch(() => caches.match(e.request, { ignoreSearch: true }).then(m => m || caches.match("index.html"))));
});
