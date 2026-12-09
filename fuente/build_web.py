"""Crea la versión independiente (PWA) de Cimas en Escritorio/cimas/web, lista para subir a Netlify."""
import json, os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(H, "site")
WEB = os.path.join(os.path.dirname(H), "web")
os.makedirs(WEB, exist_ok=True)
# datos: mapa, globo, maquetas, fotos e iconos
for d in ("w", "g", "p2", "wk"):
    src, dst = os.path.join(SITE, d), os.path.join(WEB, d)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("w-vinson.txt"))
for f in os.listdir(SITE):
    if f.startswith("photos_") or f in ("thumbs.jpg",):
        shutil.copy2(os.path.join(SITE, f), WEB)
for f in ("icon-192.png", "icon-512.png", "apple-touch-icon.png"):
    shutil.copy2(os.path.join(H, f), WEB)
shutil.copy2(os.path.join(H, "apple-touch-icon.png"), os.path.join(WEB, "apple-touch-icon-precomposed.png"))
# icono "maskable" para Android: el mismo, con margen
from PIL import Image
im = Image.open(os.path.join(H, "icono-cimas-1024.png")).convert("RGB")
m = Image.new("RGB", (1024, 1024), (0, 0, 0)); m.paste(im.resize((820, 820), Image.LANCZOS), (102, 102))
m.resize((512, 512), Image.LANCZOS).save(os.path.join(WEB, "icon-maskable-512.png"))
json.dump({
  "name": "Cimas", "short_name": "Cimas", "description": "Tus cumbres y las montañas del mundo en 3D",
  "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
  "background_color": "#000000", "theme_color": "#000000", "lang": "es",
  "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
}, open(os.path.join(WEB, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open(os.path.join(WEB, "sw.js"), "w", encoding="utf-8").write(r"""// Cimas: guarda lo que ya has visto para usarlo sin cobertura
const CACHE = 'cimas-v3', TILES = 'cimas-teselas-v1', TMAX = 3000;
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
""")
subprocess.check_call([sys.executable, "-I", os.path.join(H, "assemble3.py"), os.path.join(WEB, "index.html"), "web"])
open(os.path.join(WEB, "_headers"), "w").write("/sw.js\n  Cache-Control: no-cache\n/index.html\n  Cache-Control: no-cache\n/\n  Cache-Control: no-cache\n/manifest.webmanifest\n  Content-Type: application/manifest+json\n")
n = sum(len(fs) for _, _, fs in os.walk(WEB)); sz = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(WEB) for f in fs)
print("web listo:", n, "archivos,", round(sz / 1e6, 1), "MB")


