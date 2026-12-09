// Cimas: guarda lo que ya has visto para usarlo sin cobertura
const CACHE = 'cimas-v6', TILES = 'cimas-teselas-v1', TMAX = 3000;
const APP = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './thumbs.jpg'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(APP)).catch(()=>{})); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('cimas-v') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
let puts = 0;
async function trim(c){ const ks = await c.keys(); for (let i = 0; i < ks.length - TMAX; i++) await c.delete(ks[i]); }
self.addEventListener('fetch', e => {
  const req = e.request; if (req.method !== 'GET') return;
  const u = new URL(req.url);
  // teselas de foto aérea y relieve: se guardan las últimas 3000 que has visto
  if (/arcgisonline\.com$/.test(u.host) || u.pathname.startsWith('/elevation-tiles-prod/')) {
    e.respondWith(caches.open(TILES).then(async c => {
      const hit = await c.match(req); if (hit) return hit;
      const r = await fetch(req); if (r.ok) { c.put(req, r.clone()); if (++puts % 150 === 0) trim(c); } return r;
    }));
    return;
  }
  const page = u.origin === location.origin && (u.pathname.endsWith('/') || u.pathname.endsWith('/index.html'));
  if (page) {   // la app: primero la red (para recibir mejoras), si no hay, la guardada
    e.respondWith(fetch(req).then(r => { caches.open(CACHE).then(c => c.put(req, r.clone())); return r; }).catch(() => caches.match(req).then(r => r || caches.match('./index.html'))));
    return;
  }
  const data = (u.origin === location.origin) || /cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com/.test(u.host);
  if (!data) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const hit = await c.match(req); if (hit) return hit;
    const r = await fetch(req); if (r.ok || r.type === 'opaque') c.put(req, r.clone()); return r;
  }));
});
