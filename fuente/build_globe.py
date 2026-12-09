"""Globo terráqueo: vista general (relieve 0,5° + satélite 4096x2048) y 18 secciones de 60°x60° con más detalle."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad")
sys.path.insert(0, HERE)
from geo import sample
from packlib import dem_bytes, jpeg_bytes, write_pack
OUT = os.path.join(HERE, "site", "g")
ML = 85.0  # límite de la proyección Mercator de las fuentes

def sat(z, lons, lats):
    la = np.clip(lats, -ML, ML)
    rgb = sample("sat", z, lons, la, threads=4)
    # casquetes polares fuera de la fuente: hielo (sur) / océano helado (norte)
    for i, v in enumerate(lats):
        if v > ML: rgb[i] = rgb[i] * 0.3 + np.array([205, 215, 225]) * 0.7
        if v < -ML: rgb[i] = np.array([232, 238, 244])
    return rgb
def dem(z, lons, lats):
    return np.maximum(sample("dem", z, lons, np.clip(lats, -ML, ML), threads=8), 0)

# vista general
st = 0.5
lons = np.arange(-180, 180 + st / 2, st); lats = np.arange(90, -90 - st / 2, -st)
g = dem(4, lons, lats)
W, H = 4096, 2048
il = -180 + (np.arange(W) + 0.5) / W * 360; ia = 90 - (np.arange(H) + 0.5) / H * 180
write_pack(os.path.join(OUT, "ov.txt"), dict(w=len(lons), h=len(lats), s=1.0, b=[-180, 180, -90, 90]),
           dem_bytes(g, 1.0), jpeg_bytes(sat(4, il, ia), (W, H), q=80))
print("overview", g.shape, flush=True)

# secciones de 60°x60°
patches = []
for r, (la0, la1) in enumerate([(30, 90), (-30, 30), (-90, -30)]):
    for c in range(6):
        lo0 = -180 + c * 60; lo1 = lo0 + 60
        st = 0.125
        lons = np.arange(lo0, lo1 + st / 2, st); lats = np.arange(la1, la0 - st / 2, -st)
        g = dem(6, lons, lats)
        S = 2048
        il = lo0 + (np.arange(S) + 0.5) / S * 60; ia = la1 - (np.arange(S) + 0.5) / S * 60
        name = f"p{r}{c}"
        write_pack(os.path.join(OUT, name + ".txt"), dict(w=len(lons), h=len(lats), s=1.0, b=[lo0, lo1, la0, la1]),
                   dem_bytes(g, 1.0), jpeg_bytes(sat(5, il, ia), (S, S), q=80))
        patches.append(dict(id=name, b=[lo0, lo1, la0, la1], mx=round(float(g.max()))))
        print(name, round(float(g.max())), flush=True)
json.dump(dict(patches=patches), open(os.path.join(HERE, "globe.json"), "w"))
print("done")
