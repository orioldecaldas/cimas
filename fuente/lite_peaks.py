"""Miles de cimas del mundo desde Wikidata (las que tienen artículo en Wikipedia en es/en/fr/de/it/ca).
Resultado: lite_raw.json (sin filtrar)."""
import json, os, time, urllib.request, urllib.parse
H = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project)", "Accept": "application/sparql-results+json"}
CLS = "wd:Q8502 wd:Q8072 wd:Q207326 wd:Q169358 wd:Q1595289 wd:Q212057 wd:Q54050"   # montaña, volcán, cima, estratovolcán, montaña sagrada, volcán en escudo, colina
WIKIS = ["es", "en", "fr", "de", "it", "ca"]
Q = """SELECT ?item ?lat ?lon ?ele ?es ?en ?any ?cc WHERE {
  VALUES ?cls { %s }
  ?item wdt:P31 ?cls .
  ?art schema:about ?item ; schema:isPartOf <https://%s.wikipedia.org/> .
  ?item p:P2044/psn:P2044/wikibase:quantityAmount ?ele .
  ?item p:P625/psv:P625 [ wikibase:geoLatitude ?lat ; wikibase:geoLongitude ?lon ] .
  FILTER(?ele >= %d && ?lon >= %d && ?lon < %d)
  OPTIONAL { ?item rdfs:label ?es FILTER(lang(?es) = "es") }
  OPTIONAL { ?item rdfs:label ?en FILTER(lang(?en) = "en") }
  OPTIONAL { ?art rdfs:label ?any }
  OPTIONAL { ?item wdt:P17/wdt:P297 ?cc }
}"""
out = {}
for wiki in WIKIS:
    for lo in range(-180, 180, 60):
        q = Q % (CLS, wiki, 300, lo, lo + 60)
        for a in range(5):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q}), headers=UA), timeout=120))
                break
            except Exception as e:
                print("reintento", wiki, lo, getattr(e, "code", e), flush=True); time.sleep(15 * (a + 1)); r = None
        if not r: continue
        n0 = len(out)
        for b in r["results"]["bindings"]:
            qid = b["item"]["value"].rsplit("/", 1)[1]
            g = lambda k: b[k]["value"] if k in b else None
            rec = out.setdefault(qid, dict(q=qid, lat=float(g("lat")), lon=float(g("lon")), ele=float(g("ele")), es=None, en=None, any=None, cc=None, wikis=[]))
            for k in ("es", "en", "any", "cc"):
                if not rec[k] and g(k): rec[k] = g(k)
            if wiki not in rec["wikis"]: rec["wikis"].append(wiki)
        print(wiki, lo, len(r["results"]["bindings"]), "nuevas", len(out) - n0, "total", len(out), flush=True)
        time.sleep(2)
json.dump(list(out.values()), open(os.path.join(H, "lite_raw.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("HECHO", len(out))
