import json, os, sys, time, re, unicodedata, urllib.request, urllib.parse, urllib.error, hashlib
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project" + ("; " + os.environ["CIMAS_CONTACT"] if os.environ.get("CIMAS_CONTACT") else "") + ")"}
meta = json.load(open(SP + r"\peaks_meta.json", encoding="utf-8"))["peaks"]
src = json.load(open(SP + r"\photo_src.json", encoding="utf-8"))
ent = json.load(open(SP + r"\wd_entities.json", encoding="utf-8"))
src["montsec-d-ares"]["qid"] = "Q5351639"
src.pop("el-cabezo", None)
CACHE = SP + r"\api_cache.json"
cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
last = [0.0]
def fetch(url, binary=False, gap=3.0):
    for a in range(8):
        w = gap - (time.time() - last[0])
        if w > 0: time.sleep(w)
        last[0] = time.time()
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            ra = e.headers.get("Retry-After")
            wait = 300
            print("HTTP", e.code, "wait", wait, flush=True); time.sleep(wait)
        except Exception as e:
            time.sleep(5 * (a + 1))
    print("FAILED", url[:140], flush=True); return None
def api(host, **params):
    url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(params, format="json", formatversion=2))
    if url in cache: return cache[url]
    js = fetch(url) or {}
    if js: cache[url] = js; json.dump(cache, open(CACHE, "w", encoding="utf-8"))
    return js
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return "".join(c for c in s if unicodedata.category(c) != "Mn")

if src["montsec-d-ares"]["qid"] not in ent:
    ent.update(api("www.wikidata.org", action="wbgetentities", ids="Q5351639", props="claims|sitelinks").get("entities", {}))

# 1) imágenes principales de Wikipedia, agrupadas por wiki (50 títulos por petición)
pageimg = {}
for site in ("eswiki", "cawiki", "enwiki", "frwiki"):
    titles = sorted({ent.get(r["qid"], {}).get("sitelinks", {}).get(site, {}).get("title") for r in src.values()} - {None})
    for i in range(0, len(titles), 50):
        js = api(site[:2] + ".wikipedia.org", action="query", prop="pageimages", piprop="name", redirects=1, titles="|".join(titles[i:i + 50]))
        q = js.get("query", {})
        back = {}
        for n in q.get("normalized", []) + q.get("redirects", []): back[n["to"]] = back.get(n["from"], n["from"])
        for pg in q.get("pages", []):
            if pg.get("pageimage"): pageimg[(site, back.get(pg["title"], pg["title"]))] = pg["pageimage"]
    print(site, "ok", flush=True)

cands = {}
for p in meta:
    r = src.get(p["id"])
    if not r: cands[p["id"]] = []; continue
    e = ent.get(r["qid"], {}); cl = e.get("claims", {})
    files = [("p18", c["mainsnak"]["datavalue"]["value"]) for c in cl.get("P18", []) if "datavalue" in c["mainsnak"]]
    for site in ("eswiki", "cawiki", "enwiki", "frwiki"):
        t = e.get("sitelinks", {}).get(site, {}).get("title")
        if t and (site, t) in pageimg: files.append((site, pageimg[(site, t)]))
    cat = next((c["mainsnak"]["datavalue"]["value"] for c in cl.get("P373", []) if "datavalue" in c["mainsnak"]), None)
    if cat:
        js = api("commons.wikimedia.org", action="query", list="categorymembers", cmtitle="Category:" + cat, cmtype="file", cmlimit=80)
        mem = [m["title"].split(":", 1)[1] for m in js.get("query", {}).get("categorymembers", [])]
        mem = [m for m in mem if re.search(r"\.(jpe?g)$", m, re.I)]
        tok = re.findall(r"[a-z]{4,}", norm(p["name"]))
        mem.sort(key=lambda m: -sum(t in norm(m) for t in tok))
        files += [("cat", m) for m in mem[:7]]
    seen = set(); out = []
    for s, f in files:
        f = f.replace("_", " ")
        if f not in seen: seen.add(f); out.append({"src": s, "file": f})
    cands[p["id"]] = out
print("cands collected", flush=True)

allf = sorted({c["file"] for L in cands.values() for c in L})
info = {}
strip = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()
for i in range(0, len(allf), 40):
    js = api("commons.wikimedia.org", action="query", prop="imageinfo", iiprop="size|url|extmetadata", iiurlwidth=900,
             iiextmetadatafilter="Artist|LicenseShortName", titles="|".join("File:" + f for f in allf[i:i + 40]))
    q = js.get("query", {})
    back = {n["to"]: n["from"] for n in q.get("normalized", [])}
    for pg in q.get("pages", []):
        ii = (pg.get("imageinfo") or [None])[0]
        if not ii: continue
        md = ii.get("extmetadata", {})
        t = back.get(pg["title"], pg["title"]).split(":", 1)[1]
        info[t] = dict(w=ii["width"], h=ii["height"], thumb=ii.get("thumburl"), page=ii.get("descriptionurl"),
                       artist=strip(md.get("Artist", {}).get("value"))[:80], lic=strip(md.get("LicenseShortName", {}).get("value")))
print("imageinfo", len(info), "of", len(allf), flush=True)
for pid, L in cands.items():
    for c in L: c.update(info.get(c["file"], {}))
    cands[pid] = [c for c in L if c.get("thumb") and c.get("w", 0) >= 800]
json.dump(cands, open(SP + r"\photo_cands.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)

if "--nothumbs" in sys.argv: print("DONE api", flush=True); sys.exit(0)
os.makedirs(SP + r"\pc", exist_ok=True)
todo = [c for L in cands.values() for c in L if c["src"] != "cat"] + [c for L in cands.values() for c in L if c["src"] == "cat"]
for k, c in enumerate(todo):
    fn = os.path.join(SP, "pc", hashlib.md5(c["file"].encode()).hexdigest() + ".jpg")
    if os.path.exists(fn): continue
    data = fetch(c["thumb"].replace("/900px-", "/330px-"), binary=True, gap=0.7)
    if data: open(fn, "wb").write(data)
    if k % 50 == 0: print("thumbs", k, "/", len(todo), flush=True)
print("DONE candidates", len(todo), "peaks without", [k for k, L in cands.items() if not L], flush=True)



