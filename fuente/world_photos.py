"""Fotos candidatas de los picos del mundo (Wikidata P18, imagen principal de Wikipedia y categoría de Commons)."""
import json, os, re, time, hashlib, unicodedata, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__))
SPD = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project" + ("; " + os.environ["CIMAS_CONTACT"] if os.environ.get("CIMAS_CONTACT") else "") + ")"}
peaks = json.load(open(os.path.join(HERE, "world_peaks.json"), encoding="utf-8"))
last = [0.0]
def fetch(url, binary=False, gap=2.5):
    for a in range(6):
        w = gap - (time.time() - last[0])
        if w > 0: time.sleep(w)
        last[0] = time.time()
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return d if binary else json.loads(d)
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, flush=True); time.sleep(240 if e.code == 429 else 5)
        except Exception: time.sleep(5)
    return None
def api(host, **p): return fetch(f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(p, format="json", formatversion=2))) or {}
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return "".join(c for c in s if unicodedata.category(c) != "Mn")
def slug(s): return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")
cands = {}
for p in peaks:
    pid = "w-" + slug(p["name"])
    files = [("p18", f) for f in p.get("p18", [])]
    for site, t in p.get("sites", {}).items():
        js = api(site[:2] + ".wikipedia.org", action="query", prop="pageimages", piprop="name", titles=t)
        for pg in js.get("query", {}).get("pages", []):
            if pg.get("pageimage"): files.append((site, pg["pageimage"]))
    if p.get("p373"):
        js = api("commons.wikimedia.org", action="query", list="categorymembers", cmtitle="Category:" + p["p373"], cmtype="file", cmlimit=80)
        mem = [m["title"].split(":", 1)[1] for m in js.get("query", {}).get("categorymembers", []) if re.search(r"\.jpe?g$", m["title"], re.I)]
        tok = re.findall(r"[a-z]{4,}", norm(p["name"]))
        mem.sort(key=lambda m: -sum(t in norm(m) for t in tok))
        files += [("cat", m) for m in mem[:7]]
    if not files:
        js = api("commons.wikimedia.org", action="query", list="search", srsearch=f'"{p["name"]}" mountain', srnamespace=6, srlimit=8)
        files += [("search", x["title"].split(":", 1)[1]) for x in js.get("query", {}).get("search", []) if re.search(r"\.jpe?g$", x["title"], re.I)]
    seen = set(); L = []
    for s, f in files:
        f = f.replace("_", " ")
        if f not in seen: seen.add(f); L.append({"src": s, "file": f})
    cands[pid] = L
    print(pid, len(L), flush=True)
allf = sorted({c["file"] for L in cands.values() for c in L}); info = {}
strip = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()
for i in range(0, len(allf), 40):
    js = api("commons.wikimedia.org", action="query", prop="imageinfo", iiprop="size|url|extmetadata", iiurlwidth=900,
             iiextmetadatafilter="Artist|LicenseShortName", titles="|".join("File:" + f for f in allf[i:i + 40]))
    q = js.get("query", {}); back = {n["to"]: n["from"] for n in q.get("normalized", [])}
    for pg in q.get("pages", []):
        ii = (pg.get("imageinfo") or [None])[0]
        if not ii: continue
        md = ii.get("extmetadata", {}); t = back.get(pg["title"], pg["title"]).split(":", 1)[1]
        info[t] = dict(w=ii["width"], h=ii["height"], thumb=ii.get("thumburl"), page=ii.get("descriptionurl"),
                       artist=strip(md.get("Artist", {}).get("value"))[:80], lic=strip(md.get("LicenseShortName", {}).get("value")))
for pid, L in cands.items():
    for c in L: c.update(info.get(c["file"], {}))
    cands[pid] = [c for c in L if c.get("thumb") and c.get("w", 0) >= 800]
json.dump(cands, open(os.path.join(HERE, "world_photo_cands.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
os.makedirs(os.path.join(SPD, "pc"), exist_ok=True)
todo = [c for L in cands.values() for c in L]
for k, c in enumerate(todo):
    fn = os.path.join(SPD, "pc", hashlib.md5(c["file"].encode()).hexdigest() + ".jpg")
    if os.path.exists(fn): continue
    d = fetch(c["thumb"].replace("/900px-", "/330px-"), binary=True, gap=0.8)
    if d: open(fn, "wb").write(d)
print("DONE", len(todo), "sin candidatas", [k for k, L in cands.items() if not L], flush=True)
