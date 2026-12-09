import os, sys, json
import numpy as np
sys.path.insert(0, r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad")
from geo import sample, save_dem, save_sat, SP
OUT = os.path.join(SP, "site")

WORLDS = {
  "es": dict(lon0=-10, lon1=5, lat0=36, lat1=44, ovstep=0.025, ovimg=(3072, 2112), ovz=9),
  "ic": dict(lon0=-19, lon1=-13, lat0=27, lat1=30, ovstep=0.0125, ovimg=(2048, 1024), ovz=10),
}
meta = {}
for wid, w in WORLDS.items():
    lon0, lon1, lat0, lat1 = w["lon0"], w["lon1"], w["lat0"], w["lat1"]
    if wid == "ic":  # tighter overview around the islands
        olon0, olon1, olat0, olat1 = -18.5, -13.25, 27.5, 29.5
    else:
        olon0, olon1, olat0, olat1 = lon0, lon1, lat0, lat1
    st = w["ovstep"]
    lons = np.arange(olon0, olon1 + st / 2, st); lats = np.arange(olat1, olat0 - st / 2, -st)
    ov = np.maximum(sample("dem", 8 if wid == "es" else 9, lons, lats), 0)
    save_dem(os.path.join(OUT, "w", f"{wid}_ov.dat"), ov)
    W, H = w["ovimg"]
    ilons = olon0 + (np.arange(W) + 0.5) / W * (olon1 - olon0)
    ilats = olat1 - (np.arange(H) + 0.5) / H * (olat1 - olat0)
    save_sat(os.path.join(OUT, "w", f"{wid}_ov.jpg"), sample("sat", w["ovz"], ilons, ilats), (W, H), q=80)
    print(wid, "overview", ov.shape, flush=True)
    chunks = []
    for la in range(lat0, lat1):
        for lo in range(lon0, lon1):
            # land test on overview grid
            m = (lons >= lo) & (lons <= lo + 1); n = (lats >= la) & (lats <= la + 1)
            if not m.any() or not n.any(): continue
            sub = ov[np.ix_(n, m)]
            if sub.max() < 3: continue
            N = 257
            cl = np.linspace(lo, lo + 1, N); ca = np.linspace(la + 1, la, N)
            g = np.maximum(sample("dem", 10, cl, ca), 0)
            save_dem(os.path.join(OUT, "w", f"{wid}_{la}_{lo}.dat"), g)
            S = 1024
            il = lo + (np.arange(S) + 0.5) / S; ia = la + 1 - (np.arange(S) + 0.5) / S
            save_sat(os.path.join(OUT, "w", f"{wid}_{la}_{lo}.jpg"), sample("sat", 10, il, ia), (S, S), q=80)
            chunks.append([la, lo, round(float(g.max()))])
            print(wid, la, lo, "max", round(float(g.max())), flush=True)
    meta[wid] = dict(ov=[olon0, olon1, olat0, olat1, len(lons), len(lats)], chunks=chunks)
json.dump(meta, open(os.path.join(OUT, "world.json"), "w"))
print("done", {k: len(v["chunks"]) for k, v in meta.items()})
