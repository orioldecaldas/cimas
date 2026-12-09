"""Maquetas de los picos del mundo (relieve + satélite), empaquetadas en site/p2/<id>.txt"""
import os, sys, json, math, re, unicodedata
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad")
sys.path.insert(0, HERE)
from geo import sample
from packlib import dem_bytes, jpeg_bytes, write_pack
from PIL import Image
peaks = json.load(open(os.path.join(HERE, "world_peaks.json"), encoding="utf-8"))
def slug(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
meta = []
os.makedirs(os.path.join(HERE, "wthumbs"), exist_ok=True)
for p in peaks:
    pid = "w-" + slug(p["name"])
    out = os.path.join(HERE, "site", "p2", pid + ".txt")
    win = p["win"]; N = 321
    mlat = 110950.0
    # recentrar en el punto más alto a menos de 700 m
    mlon = 111320.0 * math.cos(math.radians(p["lat"]))
    sl = p["lon"] + np.linspace(-700, 700, 57) / mlon; sa = p["lat"] + np.linspace(700, -700, 57) / mlat
    s = sample("dem", 13, sl, sa, threads=6)
    j, i = np.unravel_index(np.argmax(s), s.shape)
    lat, lon = float(sa[j]), float(sl[i])
    mlon = 111320.0 * math.cos(math.radians(lat)); half = win * 500
    lats = lat + np.linspace(half, -half, N) / mlat; lons = lon + np.linspace(-half, half, N) / mlon
    g = np.maximum(sample("dem", 12, lons, lats, threads=6), 0)
    S = 1536
    il = lon + (-half + (np.arange(S) + 0.5) / S * 2 * half) / mlon
    ia = lat + (half - (np.arange(S) + 0.5) / S * 2 * half) / mlat
    rgb = sample("sat", 13, il, ia, threads=4)
    if not os.path.exists(out):
        write_pack(out, dict(w=N, h=N, s=0.5), dem_bytes(g, 0.5), jpeg_bytes(rgb, (S, S), q=82))
    # miniatura de satélite (por si no hay foto)
    c = S // 2; r = int(S * 0.28)
    Image.fromarray(np.clip(rgb[c - int(r * .75):c + int(r * .75), c - r:c + r], 0, 255).astype(np.uint8)).resize((200, 150), Image.LANCZOS).save(os.path.join(HERE, "wthumbs", pid + ".jpg"))
    row = g[N // 2 - 2:N // 2 + 3].max(axis=0)
    meta.append(dict(id=pid, name=p["name"], sub=p["sub"], range=p["range"], ele=p["ele"], lat=round(lat, 5), lon=round(lon, 5),
                     cc=p["cc"], w="gl", done=False, win=win, n=N, pk=1, prof=[int(row[int(k)]) for k in np.linspace(0, N - 1, 48)]))
    print(pid, "demMax", round(float(g.max())), "img mean", round(float(rgb.mean()), 1), flush=True)
json.dump(meta, open(os.path.join(HERE, "world_meta.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("done", len(meta))
