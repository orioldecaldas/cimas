import json, urllib.request, urllib.parse
q = """[out:json][timeout:120];
(
 node["natural"="peak"]["name"~"Estela|Sacalm|Tossa d'Alp|Bastiments|Fajol|Encantat|Turb|Dona|Torreneules"](41.9,0.4,42.7,2.5);
 node["natural"="peak"]["name"~"Gorbe|Cilindro|Collarada|Ubiña"](42.6,-6.1,43.1,0.1);
 node["natural"~"peak|volcano"]["name"~"Teide"](27.5,-17,29,-16);
);
out body;"""
req = urllib.request.Request("https://overpass-api.de/api/interpreter",
    data=urllib.parse.urlencode({"data": q}).encode(), headers={"User-Agent": "peak-viewer-script"})
for e in json.load(urllib.request.urlopen(req, timeout=180))["elements"]:
    print(f"{e['tags'].get('name')!r:45s} {e['lat']:.5f},{e['lon']:.5f} ele={e['tags'].get('ele')}")
