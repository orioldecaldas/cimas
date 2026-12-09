import json, urllib.request, urllib.parse, time
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
boxes = []
for la in (35.8, 38.0, 40.0, 42.0):
    for lo in (-9.6, -5.0, -1.0, 2.0):
        boxes.append((la, lo, la + (2.2 if la < 38 else 2.0 if la < 42 else 1.9), lo + (4.6 if lo == -9.6 else 4.0 if lo == -5 else 3.0 if lo == -1 else 2.6)))
boxes.append((27.5, -18.3, 29.5, -13.3))
allel = {}
for b in boxes:
    q = f'[out:json][timeout:120];node["natural"~"^(peak|volcano)$"]["ele"]["name"]["wikidata"]({b[0]},{b[1]},{b[2]},{b[3]});out body;'
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "peak-viewer-script"})
            els = json.load(urllib.request.urlopen(req, timeout=180))["elements"]
            break
        except Exception as e:
            print("retry", b, e); time.sleep(10)
    else:
        els = []
    for e in els: allel[e["id"]] = e
    print(b, len(els))
json.dump(list(allel.values()), open(SP + r"\osm_wiki.json", "w", encoding="utf-8"), ensure_ascii=False)
print("total", len(allel))
