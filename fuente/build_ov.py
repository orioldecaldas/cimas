import os, sys, json
import numpy as np
sys.path.insert(0, r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad")
from geo import sample, save_dem, save_sat, SP
OUT = os.path.join(SP, "site")
meta = json.load(open(os.path.join(OUT, "world.json")))
olon0, olon1, olat0, olat1 = -11.0, 6.0, 34.5, 46.5
st = 0.025
lons = np.arange(olon0, olon1 + st / 2, st); lats = np.arange(olat1, olat0 - st / 2, -st)
ov = np.maximum(sample("dem", 8, lons, lats), 0)
save_dem(os.path.join(OUT, "w", "es_ov.dat"), ov)
W, H = 3840, 3456
ilons = olon0 + (np.arange(W) + 0.5) / W * (olon1 - olon0)
ilats = olat1 - (np.arange(H) + 0.5) / H * (olat1 - olat0)
save_sat(os.path.join(OUT, "w", "es_ov.jpg"), sample("sat", 9, ilons, ilats), (W, H), q=78, color=1.08)
hi = {(c[0], c[1]): c for c in meta["es"]["chunks"]}
chunks = []
for la in range(int(olat0), int(np.ceil(olat1))):
    for lo in range(int(olon0), int(olon1)):
        if (la, lo) in hi:
            chunks.append(hi[(la, lo)]); continue
        m = (lons >= max(lo, olon0)) & (lons <= min(lo + 1, olon1)); n = (lats >= max(la, olat0)) & (lats <= min(la + 1, olat1))
        if not m.any() or not n.any(): continue
        sub = ov[np.ix_(n, m)]
        if sub.max() < 3: continue
        chunks.append([la, lo, round(float(sub.max())), 1])   # 4th field = sólo baja resolución
meta["es"] = dict(ov=[olon0, olon1, olat0, olat1, len(lons), len(lats)], chunks=chunks)
json.dump(meta, open(os.path.join(OUT, "world.json"), "w"))
print("chunks", len(chunks), "low-only", sum(1 for c in chunks if len(c) > 3), ov.shape)
