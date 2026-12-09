"""Monta la app: une datos de España + mundo, miniaturas, fotos y globo, e inyecta todo en app3.html."""
import json, os, sys, math
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(H, "site")
dest = sys.argv[1]
es = json.load(open(os.path.join(H, "peaks_meta.json"), encoding="utf-8"))["peaks"]
wm = [p for p in json.load(open(os.path.join(H, "world_meta.json"), encoding="utf-8")) if p["id"] != "w-vinson"]
for p in es: p["pk"] = 1
# miniaturas de satélite unificadas (200x150, 12 columnas)
TW, TH, COLS = 200, 150, 12
old = Image.open(os.path.join(H, "thumbs_es.jpg")) if os.path.exists(os.path.join(H, "thumbs_es.jpg")) else Image.open(os.path.join(SITE, "thumbs.jpg"))
if not os.path.exists(os.path.join(H, "thumbs_es.jpg")): old.save(os.path.join(H, "thumbs_es.jpg"), quality=95)
allp = es + wm
rows = math.ceil(len(allp) / COLS)
sheet = Image.new("RGB", (TW * COLS, TH * rows), (20, 30, 40))
for p in es:
    i = p["t"]; sheet.paste(old.crop(((i % COLS) * TW, (i // COLS) * TH, (i % COLS + 1) * TW, (i // COLS + 1) * TH)), ((i % COLS) * TW, (i // COLS) * TH))
for k, p in enumerate(wm):
    p["t"] = len(es) + k
    im = Image.open(os.path.join(H, "wthumbs", p["id"] + ".jpg")).convert("RGB")
    sheet.paste(im, ((p["t"] % COLS) * TW, (p["t"] // COLS) * TH))
sheet.save(os.path.join(SITE, "thumbs.jpg"), "JPEG", quality=84, optimize=True, progressive=True)
pm = json.load(open(os.path.join(H, "photo_map.json"), encoding="utf-8"))
for p in allp:
    if p["id"] in pm["map"]: p["ph"] = pm["map"][p["id"]]
    else: p.pop("ph", None)
w = json.load(open(os.path.join(SITE, "world.json")))
g = json.load(open(os.path.join(H, "globe.json")))
data = ("window.PK=" + json.dumps(allp, ensure_ascii=False, separators=(",", ":")) + ";\n"
        "window.WORLD=" + json.dumps(w, separators=(",", ":")) + ";\n"
        "window.GLOBE=" + json.dumps(g, separators=(",", ":")) + ";\n"
        "window.THUMB=" + json.dumps(dict(url="thumbs.jpg", cols=COLS, rows=rows)) + ";\n"
        "window.PHOTO=" + json.dumps(pm["photo"]) + ";\n"
        "window.WK=" + json.dumps(json.load(open(os.path.join(H, "wikiloc.json"), encoding="utf-8")), ensure_ascii=False, separators=(",", ":")) + ";\n"
        "window.LITE=" + open(os.path.join(H, "lite.json"), encoding="utf-8").read() + ";")
t = open(os.path.join(H, "app3.html"), encoding="utf-8").read()
html = t.replace("/*__DATA__*/", data)
if len(sys.argv) > 2 and sys.argv[2] == "web":
    html = ('<!doctype html>\n<html lang="es"><head><meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Cimas">\n'
            '<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png"><link rel="apple-touch-icon-precomposed" sizes="180x180" href="apple-touch-icon-precomposed.png">\n<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png"><meta name="theme-color" content="#000000">\n'
            '<style>[hidden]{display:none!important}html,body{margin:0;background:#0b1219}</style></head><body>\n'
            + html +
            '\n<script>if ("serviceWorker" in navigator) addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(()=>{}));</script>\n</body></html>')
elif len(sys.argv) > 2:
    html = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<style>[hidden]{display:none!important}body{margin:0}</style><script>window.requestAnimationFrame=cb=>setTimeout(()=>cb(performance.now()),100)</script>' + html)
open(dest, "w", encoding="utf-8").write(html)
print("ok peaks", len(allp), "bytes", len(html))


