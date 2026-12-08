/* オフライン用：一度開いたページ・データ・授業の音声を端末に保存しておき、電波がないときはそれを使う。
   - ページ（index.html）と data.json は「ネットを先に試し、だめなら保存した分」（更新がすぐ届くように）
   - 授業の音声とアイコン・フォントは「保存した分を先に使う」（音声のURLは長さ付き ?v= なので、作り直すと別物として取り直す） */
const CACHE = "ccna-master-v1";
const CORE = ["./", "index.html", "data.json", "manifest.webmanifest", "img/icon.svg", "img/icon-192.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

async function networkFirst(req) {
  const c = await caches.open(CACHE);
  try {
    // ブラウザの保存（GitHub は最大10分）を使わず、毎回サーバーに新しいかを確かめる。
    // 古いアプリの画面と新しい data.json が組み合わさって、表示がずれるのを防ぐ
    const r = await fetch(req.mode === "navigate" ? req.url : req, { cache: "no-cache" });
    if (r && r.ok) c.put(req.mode === "navigate" ? "index.html" : req.url.split("?")[0], r.clone());
    return r;
  } catch (err) {
    const hit = await c.match(req.mode === "navigate" ? "index.html" : req.url.split("?")[0]);
    if (hit) return hit;
    throw err;
  }
}

/* 音声：保存した全体から、要求された範囲（Range）だけを切り出して返す（再生位置の移動に対応） */
async function rangeFrom(resp, range) {
  const buf = await resp.arrayBuffer(), size = buf.byteLength;
  const m = /bytes=(\d*)-(\d*)/.exec(range || "");
  let s = m && m[1] ? +m[1] : 0, e = m && m[2] ? +m[2] : size - 1;
  if (m && !m[1] && m[2]) { s = size - +m[2]; e = size - 1; }
  e = Math.min(e, size - 1);
  return new Response(buf.slice(s, e + 1), { status: 206, headers: {
    "Content-Type": resp.headers.get("Content-Type") || "audio/mpeg",
    "Content-Range": `bytes ${s}-${e}/${size}`, "Content-Length": String(e - s + 1), "Accept-Ranges": "bytes" } });
}
async function cacheFirst(req) {
  const c = await caches.open(CACHE);
  const hit = await c.match(req.url);
  const range = req.headers.get("range");
  if (hit) return range ? rangeFrom(hit, range) : hit;
  if (range) return fetch(req);   // 途中からの読み込みはそのままネットへ（全体はアプリ側の読み込みで保存される）
  const r = await fetch(req);
  if (r && r.ok && r.status === 200) c.put(req.url, r.clone());
  return r;
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const u = new URL(req.url);
  const same = u.origin === self.location.origin;
  if (req.mode === "navigate" || (same && /\/(index\.html|data\.json)$/.test(u.pathname))) { e.respondWith(networkFirst(req)); return; }
  if ((same && (/\/audio\/l\d+\.mp3$/.test(u.pathname) || /\/img\//.test(u.pathname))) || /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) { e.respondWith(cacheFirst(req)); return; }
});
