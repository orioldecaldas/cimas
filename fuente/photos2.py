import json, os, sys, time, urllib.request, urllib.parse, re
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
UA = {"User-Agent": "personal-peak-viewer/1.0 (non-commercial hobby app)"}
meta = json.load(open(SP + r"\peaks_meta.json", encoding="utf-8"))["peaks"]
src = json.load(open(SP + r"\photo_src.json", encoding="utf-8"))
def get(url, tries=5):
    for a in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:
            time.sleep(3 + 4 * a)
    print("FAILED", url[:120]); return {}
def wd(params): return get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(dict(params, format="json")))

# wrong matches -> search by better names
FIXQ = {"el-cabezo": "La Mira Gredos", "montsec-d-ares": "Montsec d'Ares", "pico-de-urbion": "Pico Urbión"}
for pid, q in FIXQ.items():
    js = wd({"action": "wbsearchentities", "search": q, "language": "es", "limit": 5})
    print(pid, [(x["id"], x.get("label"), x.get("description")) for x in js.get("search", [])])

qids = sorted({r["qid"] for r in src.values()})
ent = {}
for i in range(0, len(qids), 25):
    js = wd({"action": "wbgetentities", "ids": "|".join(qids[i:i + 25]), "props": "claims|sitelinks"})
    ent.update(js.get("entities", {}))
    time.sleep(0.5)
print("entities", len(ent), "of", len(qids))
json.dump(ent, open(SP + r"\wd_entities.json", "w", encoding="utf-8"), ensure_ascii=False)
