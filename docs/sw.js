/* offline cache for the installed app - stale-while-revalidate, so a newer upload is picked up on the next launch */
const CACHE = "inverter-ts-2026.11.27-3-a482b8814f";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== self.location.origin) return;
  const name = "./" + url.pathname.split("/").pop();
  const key = name === "./" ? "./index.html" : name;
  if (!FILES.includes(key)) return;   // only the app shell is cached: pack.json update checks and downloads always use the network
  e.respondWith(caches.open(CACHE).then((c) => c.match(key).then((hit) => {
    const net = fetch(req).then((res) => { if (res && res.ok && res.type === "basic") c.put(key, res.clone()); return res; }).catch(() => hit);
    return hit || net;
  })));
});
