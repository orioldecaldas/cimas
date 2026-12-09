import json, math, os, re, sys, time, unicodedata, urllib.request, urllib.parse
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
UA = {"User-Agent": "personal-peak-viewer/1.0 (non-commercial hobby app)"}
meta = json.load(open(SP + r"\peaks_meta.json", encoding="utf-8"))["peaks"]
wiki = json.load(open(SP + r"\osm_wiki.json", encoding="utf-8"))

def get(url, tries=4):
    for a in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:
            time.sleep(2 + 3 * a)
    return {}
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s)
STOP = {"pic", "pico", "puig", "de", "la", "el", "les", "los", "del", "d", "l", "tuc", "tuca", "monte", "mont", "pena", "cerro", "punta", "alto", "tossa", "turo", "sierra", "serra"}
def toks(s): return {t for t in norm(s).split() if t not in STOP and len(t) > 2}
def dist(a, b, c, d): return math.hypot((b - d) * 111.32 * math.cos(math.radians(a)), (a - c) * 110.95)

res = {}
for p in meta:
    best = None
    for e in wiki:
        d = dist(p["lat"], p["lon"], e["lat"], e["lon"])
        if d > 2.0: continue
        names = " ".join(v for k, v in e["tags"].items() if k.startswith("name"))
        score = d - (1.5 if toks(p["name"]) & toks(names) else 0)
        if best is None or score < best[0]: best = (score, e["tags"]["wikidata"], d, names[:40])
    if best and best[0] < 0.6:
        res[p["id"]] = {"qid": best[1], "how": f"osm d={best[2]:.2f} {best[3]}"}
    else:
        # wikidata search by name, keep the one with coordinates close by
        js = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbsearchentities", "search": p["name"], "language": "es", "limit": 10, "format": "json"}))
        ids = [x["id"] for x in js.get("search", [])]
        if ids:
            ents = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(ids), "props": "claims", "format": "json"})).get("entities", {})
            for q in ids:
                c = ents.get(q, {}).get("claims", {}).get("P625")
                if not c: continue
                v = c[0]["mainsnak"].get("datavalue", {}).get("value")
                if v and dist(p["lat"], p["lon"], v["latitude"], v["longitude"]) < 3:
                    res[p["id"]] = {"qid": q, "how": "search"}; break
    print(p["name"], res.get(p["id"]), flush=True)

# P18 image + sitelinks
qids = sorted({r["qid"] for r in res.values()})
ent = {}
for i in range(0, len(qids), 45):
    js = get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode({"action": "wbgetentities", "ids": "|".join(qids[i:i + 45]), "props": "claims|sitelinks", "format": "json"}))
    ent.update(js.get("entities", {}))
for pid, r in res.items():
    e = ent.get(r["qid"], {})
    imgs = [c["mainsnak"]["datavalue"]["value"] for c in e.get("claims", {}).get("P18", []) if "datavalue" in c["mainsnak"]]
    r["p18"] = imgs
    r["sites"] = {k: v["title"] for k, v in e.get("sitelinks", {}).items() if k in ("eswiki", "cawiki", "frwiki", "enwiki", "euwiki", "glwiki")}
json.dump(res, open(SP + r"\photo_src.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("matched", len(res), "with P18", sum(1 for r in res.values() if r["p18"]))
