/* Service worker for the standalone Madhwa pages. Cache name changes with every build, so old files are dropped. */
const V = "m16-2026-12-31", IMG = "m16-img";
const SHELL = ["library.html", "index.html", "manifest.webmanifest", "img/icon-192.png", "img/icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V && k !== IMG).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url);
  if (u.origin === location.origin && /\/(thumb|share)\//.test(u.pathname)) {   // our own small pictures: show the saved one at once, refresh in the background
    e.respondWith(caches.open(IMG).then(async c => {
      const hit = await c.match(r);
      const net = fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    }));
    return;
  }
  if (u.origin === location.origin) {                      // our own pages: newest from the network, else the saved copy
    e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r).then(m => m || (r.mode === "navigate" ? caches.match("library.html") : Response.error()))));
    return;
  }
  if (u.hostname === "i.ytimg.com") {                      // reel thumbnails: show the saved one at once, refresh in the background
    e.respondWith(caches.open(IMG).then(async c => {
      const hit = await c.match(r);
      const net = fetch(r).then(res => { c.put(r, res.clone()); c.keys().then(k => { if (k.length > 400) c.delete(k[0]); }); return res; }).catch(() => hit);
      return hit || net;
    }));
  }
});
