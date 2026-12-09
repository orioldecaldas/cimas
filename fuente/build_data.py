import json, math, sys, io, os, base64, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
sys.path.insert(0, SP)
from peaks import PEAKS
osm = json.load(open(os.path.join(SP, "osm.json"), encoding="utf-8"))

# manual fixes (verified with second OSM lookup): name -> (lat, lon, official ele or None)
FIX = {
 "Cogulló d'Estela": (42.12160, 1.78709, 1870),
 "Bastiments": (42.42622, 2.23286, 2881),
 "Gra de Fajol": (42.41548, 2.24775, 2714),
 "Gran Encantat": (42.56841, 1.01484, 2748),
 "Turbón": (42.41677, 0.50521, 2492),
 "Cilindro de Marboré": (42.68479, 0.02387, 3325),
 "Collarada": (42.71422, -0.47063, 2886),
 "Peña Ubiña": (43.01833, -5.95673, 2417),
 "Gorbea": (43.03394, -2.78137, 1482),
 "Teide": (28.27269, -16.64227, 3715),
 "Tossa Plana de Lles": (None, None, 2905),
 "Mesa de los Tres Reyes": (None, None, 2444),
 "Pic de Casamanya": (None, None, 2752),
 "Montcau": (None, None, 1056),
}
SKIP = {"Puig Sacalm", "Tossa d'Alp"}  # not found reliably

Z = 13
cache = {}
def tile(z, x, y):
    k = (z, x, y)
    if k in cache: return cache[k]
    path = os.path.join(SP, "tiles", f"{z}_{x}_{y}.png")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "peak-viewer-script"}), timeout=60).read()
        open(path, "wb").write(data)
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    e = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    cache[k] = e
    return e

def lonlat_to_px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y

def build(lat, lon, win_m, N, z):
    mlat = 111320.0; mlon = 111320.0 * math.cos(math.radians(lat))
    half = win_m / 2
    lats = lat + np.linspace(half, -half, N) / mlat
    lons = lon + np.linspace(-half, half, N) / mlon
    LON, LAT = np.meshgrid(lons, lats)
    px = (LON + 180) / 360 * 256 * 2 ** z
    py = (1 - np.log(np.tan(np.radians(LAT)) + 1 / np.cos(np.radians(LAT))) / np.pi) / 2 * 256 * 2 ** z
    tx0, ty0 = int(px.min() // 256), int(py.min() // 256)
    tx1, ty1 = int(px.max() // 256), int(py.max() // 256)
    need = [(z, x, y) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(lambda t: tile(*t), need))
    W = (tx1 - tx0 + 1) * 256; H = (ty1 - ty0 + 1) * 256
    mos = np.zeros((H, W))
    for (_, x, y) in need:
        mos[(y - ty0) * 256:(y - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = tile(z, x, y)
    fx = px - tx0 * 256 - 0.5; fy = py - ty0 * 256 - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, W - 2); y0 = np.clip(np.floor(fy).astype(int), 0, H - 2)
    dx = np.clip(fx - x0, 0, 1); dy = np.clip(fy - y0, 0, 1)
    g = (mos[y0, x0] * (1 - dx) * (1 - dy) + mos[y0, x0 + 1] * dx * (1 - dy)
         + mos[y0 + 1, x0] * (1 - dx) * dy + mos[y0 + 1, x0 + 1] * dx * dy)
    return g

out = []
for (name, ele, alat, alon, cc, rng, key, done) in PEAKS:
    if name in SKIP: continue
    lat, lon = (osm[name][0], osm[name][1]) if name in osm else (alat, alon)
    if name in FIX:
        f = FIX[name]
        if f[0] is not None: lat, lon = f[0], f[1]
        if f[2] is not None: ele = f[2]
    win = 14000 if name == "Teide" else 10000 if name in ("Mont Blanc", "Aneto", "Mulhacén") else 7000
    z = 12 if name == "Teide" else Z
    N = 160 if done else 128
    g = build(lat, lon, win, N, z)
    g = np.maximum(g, 0)
    q = np.clip(np.round(g * 10), 0, 65535).astype("<u2")
    out.append(dict(name=name, ele=ele, lat=round(lat, 5), lon=round(lon, 5), cc=cc, range=rng, done=done,
                    win=win, n=N, demMax=round(float(g.max())), h=base64.b64encode(q.tobytes()).decode()))
    print(f"{name:26s} ele={ele} demCenter={g[N//2, N//2]:.0f} demMax={g.max():.0f} min={g.min():.0f}")

js = "window.PEAKS=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";"
open(os.path.join(SP, "peaks_data.js"), "w", encoding="utf-8").write(js)
print("bytes", len(js), "peaks", len(out))
