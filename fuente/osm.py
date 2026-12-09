import json, sys, unicodedata, urllib.request, urllib.parse
sys.path.insert(0, r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad")
from peaks import PEAKS

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("’", "'")

parts = "".join(f'node["natural"="peak"]["name"](around:4000,{p[2]},{p[3]});' for p in PEAKS)
q = f"[out:json][timeout:120];({parts});out body;"
req = urllib.request.Request("https://overpass-api.de/api/interpreter",
    data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "peak-viewer-script"})
els = json.load(urllib.request.urlopen(req, timeout=180))["elements"]
print("elements", len(els))
out = {}
for p in PEAKS:
    key = norm(p[6])
    best = None
    for e in els:
        names = " | ".join(v for k, v in e["tags"].items() if k.startswith("name") or k in ("alt_name", "official_name"))
        if key in norm(names):
            d = (e["lat"] - p[2]) ** 2 + (e["lon"] - p[3]) ** 2
            if best is None or d < best[0]:
                best = (d, e)
    if best:
        e = best[1]
        out[p[0]] = [e["lat"], e["lon"], e["tags"].get("ele"), e["tags"].get("name")]
        print(f"{p[0]:28s} -> {e['tags'].get('name')!r:40s} {e['lat']:.4f},{e['lon']:.4f} ele={e['tags'].get('ele')} dist={best[0]**0.5*111:.2f}km")
    else:
        print(f"{p[0]:28s} -> NOT FOUND")
json.dump(out, open(r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad\osm.json", "w"), ensure_ascii=False, indent=1)
