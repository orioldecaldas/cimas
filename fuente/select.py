import json, math, sys, re, unicodedata, urllib.request, urllib.parse
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
sys.path.insert(0, SP)
from peaks import PEAKS
osm = json.load(open(SP + r"\osm.json", encoding="utf-8"))
wiki = json.load(open(SP + r"\osm_wiki.json", encoding="utf-8"))

# ---- curated list (from v1) with fixes ----
FIX = {
 "Cogulló d'Estela": (42.12160, 1.78709, 1869),
 "Bastiments": (42.42622, 2.23286, 2881), "Gra de Fajol": (42.41548, 2.24775, 2714),
 "Gran Encantat": (42.56841, 1.01484, 2748), "Turbón": (42.41677, 0.50521, 2492),
 "Cilindro de Marboré": (42.68479, 0.02387, 3325), "Collarada": (42.71422, -0.47063, 2886),
 "Peña Ubiña": (43.01833, -5.95673, 2417), "Gorbea": (43.03394, -2.78137, 1482),
 "Teide": (28.27269, -16.64227, 3715),
 "Tossa Plana de Lles": (None, None, 2905), "Mesa de los Tres Reyes": (None, None, 2444),
 "Pic de Casamanya": (None, None, 2752),
}
SUB = {"Pedraforca": "Pollegó Superior", "Pic Vulturó": "punto culminante del Cadí", "Aneto": "techo de los Pirineos",
       "Mulhacén": "techo de la península", "Teide": "techo de España", "Pica d'Estats": "techo de Cataluña",
       "Comapedrosa": "techo de Andorra", "Moncayo": "techo del Sistema Ibérico", "Almanzor": "techo del Sistema Central",
       "Torrecerredo": "techo de la Cordillera Cantábrica", "Puig Major": "techo de Mallorca", "Turó de l'Home": "techo del Montseny",
       "Sant Jeroni": "techo de Montserrat", "La Mola": "Sant Llorenç del Munt", "Picu Urriellu": "Naranjo de Bulnes"}
RANGE_FIX = {"Taga": "Serra Cavallera · Ripollès", "Cogulló d'Estela": "Castellar del Riu · Berguedà",
             "Pic de la Dona": "Ulldeter · Ripollès", "Bastiments": "Ulldeter · Ripollès",
             "Torreneules": "Vall de Núria", "Puigmal": "Vall de Núria · Cerdanya", "Pedraforca": "Berguedà",
             "Pic Vulturó": "Serra del Cadí", "Les Agudes": "Montseny", "Turó de l'Home": "Montseny",
             "La Mola": "Sant Llorenç del Munt i l'Obac"}
DROP = {"Mont Blanc", "Puig Sacalm", "Tossa d'Alp"}

def slug(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")
def dist(a, b, c, d):
    return math.hypot((b - d) * 111.32 * math.cos(math.radians((a + c) / 2)), (a - c) * 110.95)

out = []
for (name, ele, alat, alon, cc, rng, key, done) in PEAKS:
    if name in DROP: continue
    lat, lon = (osm[name][0], osm[name][1]) if name in osm else (alat, alon)
    if name in FIX:
        f = FIX[name]
        if f[0] is not None: lat, lon = f[0], f[1]
        if f[2] is not None: ele = f[2]
    out.append(dict(name=name, sub=SUB.get(name, ""), range=RANGE_FIX.get(name, rng), ele=ele, lat=lat, lon=lon, cc=cc, done=done, src="cur"))

# ---- country tests ----
BORDER = [(-1.78,43.37),(-1.4,43.27),(-1.0,43.0),(-0.75,42.95),(-0.3,42.84),(0.0,42.69),(0.3,42.70),(0.67,42.84),(0.85,42.83),(0.97,42.79),(1.2,42.72),(1.45,42.60),(1.73,42.50),(1.97,42.45),(2.1,42.42),(2.3,42.42),(2.6,42.36),(3.0,42.47),(3.2,42.43)]
def border_lat(lon):
    for (x0,y0),(x1,y1) in zip(BORDER, BORDER[1:]):
        if x0 <= lon <= x1: return y0 + (y1-y0)*(lon-x0)/(x1-x0)
    return None
PT = [(-8.9,42.15),(-8.1,42.15),(-6.6,41.95),(-6.2,41.6),(-6.9,41.0),(-6.8,40.3),(-7.0,39.7),(-7.5,39.6),(-7.0,38.9),(-7.3,38.4),(-7.0,38.0),(-7.5,37.5),(-7.4,37.15),(-9.5,37.0),(-9.6,42.2)]
def inpoly(x, y, poly):
    c = False
    for (x0,y0),(x1,y1) in zip(poly, poly[1:]+poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1-x0)*(y-y0)/(y1-y0)+x0: c = not c
    return c
def country(lat, lon):
    if lat < 30: return "ES"
    if 1.40 <= lon <= 1.79 and 42.43 <= lat <= 42.66: return "AD?"
    if inpoly(lon, lat, PT): return "PT"
    if lat < 36.0 or (lat < 37.0 and lon > 1.0): return "AF"
    if lon > 3.35 and lat > 42.3: return "FR"
    b = border_lat(lon)
    if b is not None and lat > b + 0.004: return "FR"
    if lon < -1.78 and lat > 43.37 and lon > -1.5: return "FR"
    if lat > 43.4 and lon > -1.78: return "FR"
    return "ES"

# ---- candidates ----
cands = []
for e in wiki:
    t = e["tags"]
    try: ele = float(str(t["ele"]).replace(",", ".").split()[0])
    except: continue
    nm = t.get("name:es") or t.get("name")
    nm = nm.split(" / ")[0].split(" - ")[0].strip()
    cands.append(dict(name=nm, ele=ele, lat=e["lat"], lon=e["lon"], wd=t.get("wikidata"), cc=country(e["lat"], e["lon"])))
# isolation within candidate set
for c in cands:
    d = 9999
    for o in cands:
        if o["ele"] > c["ele"]:
            dd = dist(c["lat"], c["lon"], o["lat"], o["lon"])
            if dd < d: d = dd
    c["iso"] = d
sel = []
for c in sorted(cands, key=lambda c: -(c["ele"] * min(c["iso"], 60) ** 0.5)):
    if c["cc"] in ("PT", "AF"): continue
    if c["cc"] == "FR" and c["ele"] < 2700: continue
    if c["ele"] < 900 or c["iso"] < 6: continue
    if any(dist(c["lat"], c["lon"], o["lat"], o["lon"]) < 6 for o in out + sel): continue
    sel.append(c)
    if len(sel) >= 52: break

# ---- mountain range from Wikidata (P4552) ----
ids = [c["wd"] for c in sel if c["wd"]]
claims = {}
for i in range(0, len(ids), 45):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action":"wbgetentities","ids":"|".join(ids[i:i+45]),"props":"claims|labels","languages":"es","format":"json"})
    js = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"personal-peak-viewer/1.0"}), timeout=60))
    for k, v in js["entities"].items():
        cl = v.get("claims", {}).get("P4552", [])
        rid = cl[0]["mainsnak"].get("datavalue", {}).get("value", {}).get("id") if cl else None
        claims[k] = (rid, v.get("labels", {}).get("es", {}).get("value"))
rids = sorted({r for r, _ in claims.values() if r})
rlab = {}
for i in range(0, len(rids), 45):
    url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action":"wbgetentities","ids":"|".join(rids[i:i+45]),"props":"labels","languages":"es|ca|en","format":"json"})
    js = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"personal-peak-viewer/1.0"}), timeout=60))
    for k, v in js["entities"].items():
        L = v.get("labels", {}); rlab[k] = (L.get("es") or L.get("ca") or L.get("en") or {}).get("value")
for c in sel:
    rid, eslabel = claims.get(c["wd"], (None, None))
    c["name"] = c["name"][:1].upper() + c["name"][1:]
    rng = rlab.get(rid) if rid else None
    if not rng:
        near = min(out, key=lambda o: dist(c["lat"], c["lon"], o["lat"], o["lon"]))
        rng = near["range"] if dist(c["lat"], c["lon"], near["lat"], near["lon"]) < 30 else ""
    if c["lat"] < 30: rng = "La Palma" if c["lon"] < -17.6 and c["lat"] > 28.4 else "El Hierro" if c["lon"] < -17.8 else "La Gomera" if c["lon"] < -17.0 else "Gran Canaria" if c["lon"] < -15.2 else rng
    rng = (rng or "")[:1].upper() + (rng or "")[1:]
    cc = "AD" if c["cc"] == "AD?" else c["cc"]
    out.append(dict(name=c["name"], sub="", range=rng or "", ele=round(c["ele"]), lat=c["lat"], lon=c["lon"], cc=cc, done=False, src="auto"))

for o in out:
    o["id"] = slug(o["name"])
    o["w"] = "ic" if o["lat"] < 30 else "es"
    o["win"] = 22 if o["name"] == "Teide" else 14 if o["ele"] > 3300 else 12
seen = set()
for o in out:
    while o["id"] in seen: o["id"] += "-2"
    seen.add(o["id"])
json.dump(out, open(SP + r"\final_peaks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
for o in out:
    if o["src"] == "auto": print(f'{o["name"]:34s} {o["ele"]:5d} {o["cc"]} {o["lat"]:.3f},{o["lon"]:.3f}  {o["range"]}')
print(len(out))

