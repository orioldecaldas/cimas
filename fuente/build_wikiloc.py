"""Descarga las fotos de tus rutas de Wikiloc (pibot7) y monta una tira de fotos por ruta (site/wk/<id>.jpg)."""
import json, os, re, io, time, urllib.request
from PIL import Image, ImageOps
H = os.path.dirname(os.path.abspath(__file__))
raw = json.load(open(os.path.join(H, "wikiloc_raw.json"), encoding="utf-8"))
OUT = os.path.join(H, "site", "wk"); os.makedirs(OUT, exist_ok=True)
cache = os.path.join(H, "wk_cache"); os.makedirs(cache, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (personal app: owner's own Wikiloc photos)", "Referer": "https://es.wikiloc.com/"}
CW, CH = 400, 300
trails = []
for t in raw:
    tid = re.search(r"-(\d+)$", t["u"]).group(1)
    imgs = []
    for k, u in enumerate(t["img"][:8]):
        fn = os.path.join(cache, f"{tid}_{k}.jpg")
        if not os.path.exists(fn):
            try:
                open(fn, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()); time.sleep(0.4)
            except Exception as e:
                print("falló", u, e); continue
        try: imgs.append(Image.open(fn).convert("RGB"))
        except Exception: pass
    n = len(imgs)
    if n:
        strip = Image.new("RGB", (CW * n, CH), (20, 30, 40))
        for i, im in enumerate(imgs): strip.paste(ImageOps.fit(im, (CW, CH), Image.LANCZOS), (i * CW, 0))
        strip.save(os.path.join(OUT, tid + ".jpg"), "JPEG", quality=80, optimize=True, progressive=True)
    km = float(t["dist"].replace(" km", "").replace(".", "").replace(",", "."))
    up = int(t["up"].replace(" m", "").replace(".", ""))
    trails.append(dict(id=tid, t=t["t"], u=t["u"], d=t["c"], km=km, up=up, mx=t["maxE"], mov=t["mov"], diff=t["diff"], peaks=t.get("peaks", []), n=n))
    print(tid, n, t["t"][:50], flush=True)
json.dump(trails, open(os.path.join(H, "wikiloc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("rutas", len(trails), "con fotos", sum(1 for x in trails if x["n"]))
