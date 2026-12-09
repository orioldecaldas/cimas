import os, sys, json, math
import numpy as np
from PIL import Image, ImageEnhance
SPD = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
sys.path.insert(0, SPD)
from geo import sample, save_dem, save_sat, SP
OUT = os.path.join(SP, "site")
peaks = json.load(open(os.path.join(SP, "final_peaks.json"), encoding="utf-8"))
RANGE_PATCH = {"Sierra de Guadalupee": "Sierra de Guadalupe", "Arbizon Massif": "Macizo del Arbizon"}
NAME_PATCH = {"Caro": "Mont Caro", "Maroma": "La Maroma", "Mágina": "Pico Mágina", "Buey": "Pico del Buey", "Obispo": "Pico del Obispo"}

TW, TH, COLS = 200, 150, 12
thumbs = []
meta = []
for k, p in enumerate(peaks):
    p["range"] = RANGE_PATCH.get(p["range"], p["range"]); p["name"] = NAME_PATCH.get(p["name"], p["name"])
    win = p["win"]; N = 321
    mlat = 110950.0; mlon = 111320.0 * math.cos(math.radians(p["lat"]))
    half = win * 500
    lats = p["lat"] + np.linspace(half, -half, N) / mlat
    lons = p["lon"] + np.linspace(-half, half, N) / mlon
    g = np.maximum(sample("dem", 13, lons, lats), 0)
    save_dem(os.path.join(OUT, "p", f"{p['id']}.dat"), g)
    hi = p["done"] or p["name"] == "Teide"
    S = 2048 if hi else 1024; z = 14 if p["done"] else 13
    il = p["lon"] + (-half + (np.arange(S) + 0.5) / S * 2 * half) / mlon
    ia = p["lat"] + (half - (np.arange(S) + 0.5) / S * 2 * half) / mlat
    rgb = sample("sat", z, il, ia)
    save_sat(os.path.join(OUT, "p", f"{p['id']}.jpg"), rgb, (S, S), q=84 if hi else 82)
    # miniatura: centro de la zona con sombreado
    c = S // 2; r = int(S * 0.28)
    crop = rgb[c - int(r * 0.75):c + int(r * 0.75), c - r:c + r]
    im = Image.fromarray(np.clip(crop, 0, 255).astype(np.uint8)).resize((TW, TH), Image.LANCZOS)
    gc = g[N//2 - int(N*0.28*0.75):N//2 + int(N*0.28*0.75), N//2 - int(N*0.28):N//2 + int(N*0.28)]
    cell = win * 1000 / (N - 1)
    gy, gx = np.gradient(gc, cell)
    shade = np.clip(0.75 + (-gx * 0.7 + gy * 0.7) * 1.1, 0.35, 1.45)
    sh = Image.fromarray((np.clip(shade / 1.45, 0, 1) * 255).astype(np.uint8)).resize((TW, TH), Image.BILINEAR)
    arr = np.asarray(im).astype(np.float32) * (np.asarray(sh).astype(np.float32)[..., None] / 255 * 1.45)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.2)).enhance(1.1)
    thumbs.append(im)
    # perfil E-O por la cumbre
    row = g[N//2 - 2:N//2 + 3].max(axis=0)
    prof = [int(row[int(i)]) for i in np.linspace(0, N - 1, 48)]
    meta.append(dict(id=p["id"], name=p["name"], sub=p["sub"], range=p["range"], ele=p["ele"], lat=round(p["lat"], 5), lon=round(p["lon"], 5),
                     cc=p["cc"], w=p["w"], done=p["done"], win=win, n=N, t=k, prof=prof))
    print(k, p["name"], "maxDEM", round(float(g.max())), flush=True)

rows = math.ceil(len(thumbs) / COLS)
sheet = Image.new("RGB", (TW * COLS, TH * rows), (20, 30, 40))
for i, im in enumerate(thumbs): sheet.paste(im, ((i % COLS) * TW, (i // COLS) * TH))
sheet.save(os.path.join(OUT, "thumbs.jpg"), "JPEG", quality=84, optimize=True, progressive=True)
json.dump(dict(peaks=meta, thumb=dict(url="thumbs.jpg", cols=COLS, rows=rows)), open(os.path.join(SP, "peaks_meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("done", len(meta))
