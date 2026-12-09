"""Picos relevantes del mundo: datos base + Wikidata (coordenadas, foto, categoría de Commons)."""
import json, math, os, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project)"}
# nombre, altitud oficial, lat, lon aprox, país (ISO), cordillera, subtítulo, ventana km, nombre en inglés para Wikidata
W = [
 ("Everest", 8849, 27.9881, 86.9250, "NP", "Himalaya", "techo del mundo", 22, "Mount Everest"),
 ("K2", 8611, 35.8808, 76.5155, "PK", "Karakórum", "la montaña salvaje", 20, "K2"),
 ("Kangchenjunga", 8586, 27.7025, 88.1475, "NP", "Himalaya", "", 20, "Kangchenjunga"),
 ("Lhotse", 8516, 27.9617, 86.9333, "NP", "Himalaya", "", 18, "Lhotse"),
 ("Makalu", 8485, 27.8897, 87.0889, "NP", "Himalaya", "", 18, "Makalu"),
 ("Cho Oyu", 8188, 28.0942, 86.6608, "NP", "Himalaya", "", 18, "Cho Oyu"),
 ("Dhaulagiri", 8167, 28.6983, 83.4875, "NP", "Himalaya", "", 18, "Dhaulagiri"),
 ("Manaslu", 8163, 28.5497, 84.5597, "NP", "Himalaya", "", 18, "Manaslu"),
 ("Nanga Parbat", 8126, 35.2375, 74.5892, "PK", "Himalaya", "", 20, "Nanga Parbat"),
 ("Annapurna I", 8091, 28.5961, 83.8203, "NP", "Himalaya", "", 18, "Annapurna"),
 ("Gasherbrum I", 8080, 35.7242, 76.6964, "PK", "Karakórum", "", 16, "Gasherbrum I"),
 ("Broad Peak", 8051, 35.8106, 76.5681, "PK", "Karakórum", "", 16, "Broad Peak"),
 ("Gasherbrum II", 8035, 35.7575, 76.6531, "PK", "Karakórum", "", 16, "Gasherbrum II"),
 ("Shishapangma", 8027, 28.3525, 85.7797, "CN", "Himalaya", "", 18, "Shishapangma"),
 ("Ama Dablam", 6812, 27.8617, 86.8614, "NP", "Himalaya", "", 14, "Ama Dablam"),
 ("Kailash", 6638, 31.0675, 81.3119, "CN", "Transhimalaya", "montaña sagrada", 16, "Mount Kailash"),
 ("Aconcagua", 6961, -32.6532, -70.0109, "AR", "Andes", "techo de América", 20, "Aconcagua"),
 ("Ojos del Salado", 6893, -27.1092, -68.5414, "AR", "Andes", "volcán más alto", 20, "Ojos del Salado"),
 ("Huascarán", 6768, -9.1222, -77.6042, "PE", "Cordillera Blanca", "techo de Perú", 18, "Huascarán"),
 ("Illimani", 6438, -16.6500, -67.7833, "BO", "Cordillera Real", "", 18, "Illimani"),
 ("Chimborazo", 6263, -1.4692, -78.8175, "EC", "Andes", "", 18, "Chimborazo"),
 ("Alpamayo", 5947, -8.8792, -77.6556, "PE", "Cordillera Blanca", "", 14, "Alpamayo"),
 ("Cotopaxi", 5897, -0.6806, -78.4378, "EC", "Andes", "", 18, "Cotopaxi"),
 ("Fitz Roy", 3405, -49.2714, -73.0433, "AR", "Patagonia", "", 16, "Monte Fitz Roy"),
 ("Denali", 6190, 63.0692, -151.0070, "US", "Cordillera de Alaska", "techo de Norteamérica", 22, "Denali"),
 ("Monte Logan", 5959, 60.5672, -140.4053, "CA", "San Elías", "techo de Canadá", 20, "Mount Logan"),
 ("Pico de Orizaba", 5636, 19.0303, -97.2697, "MX", "Eje Volcánico", "techo de México", 18, "Pico de Orizaba"),
 ("Monte Whitney", 4421, 36.5785, -118.2923, "US", "Sierra Nevada (EE. UU.)", "", 14, "Mount Whitney"),
 ("Monte Rainier", 4392, 46.8529, -121.7604, "US", "Cascadas", "", 20, "Mount Rainier"),
 ("Kilimanjaro", 5895, -3.0758, 37.3533, "TZ", "Kibo", "techo de África", 24, "Mount Kilimanjaro"),
 ("Monte Kenia", 5199, -0.1521, 37.3084, "KE", "Kenia", "", 16, "Mount Kenya"),
 ("Toubkal", 4167, 31.0597, -7.9156, "MA", "Alto Atlas", "techo del norte de África", 14, "Toubkal"),
 ("Elbrus", 5642, 43.3550, 42.4392, "RU", "Cáucaso", "techo de Europa", 18, "Mount Elbrus"),
 ("Ararat", 5137, 39.7019, 44.2983, "TR", "Anatolia", "", 20, "Mount Ararat"),
 ("Damavand", 5610, 35.9550, 52.1100, "IR", "Alborz", "", 18, "Mount Damavand"),
 ("Mont Blanc", 4806, 45.8326, 6.8652, "FR", "Alpes", "techo de los Alpes", 18, "Mont Blanc"),
 ("Monte Rosa", 4634, 45.9369, 7.8669, "CH", "Alpes", "Dufourspitze", 16, "Monte Rosa"),
 ("Cervino", 4478, 45.9763, 7.6586, "CH", "Alpes", "Matterhorn", 14, "Matterhorn"),
 ("Eiger", 3967, 46.5775, 8.0053, "CH", "Alpes Berneses", "", 14, "Eiger"),
 ("Grossglockner", 3798, 47.0742, 12.6942, "AT", "Alpes", "techo de Austria", 14, "Grossglockner"),
 ("Triglav", 2864, 46.3783, 13.8367, "SI", "Alpes Julianos", "", 14, "Triglav"),
 ("Etna", 3357, 37.7510, 14.9934, "IT", "Sicilia", "volcán activo", 22, "Mount Etna"),
 ("Olimpo", 2918, 40.0859, 22.3583, "GR", "Grecia", "", 14, "Mount Olympus"),
 ("Ben Nevis", 1345, 56.7969, -5.0036, "GB", "Highlands", "techo del Reino Unido", 12, "Ben Nevis"),
 ("Galdhøpiggen", 2469, 61.6364, 8.3125, "NO", "Jotunheimen", "techo de Escandinavia", 14, "Galdhøpiggen"),
 ("Monte Fuji", 3776, 35.3606, 138.7274, "JP", "Honshu", "techo de Japón", 22, "Mount Fuji"),
 ("Kinabalu", 4095, 6.0750, 116.5583, "MY", "Borneo", "", 14, "Mount Kinabalu"),
 ("Puncak Jaya", 4884, -4.0833, 137.1833, "ID", "Sudirman", "techo de Oceanía", 16, "Puncak Jaya"),
 ("Aoraki", 3724, -43.5950, 170.1418, "NZ", "Alpes del Sur", "Mount Cook", 16, "Aoraki / Mount Cook"),
 ("Kosciuszko", 2228, -36.4560, 148.2635, "AU", "Alpes Australianos", "techo de Australia", 14, "Mount Kosciuszko"),
 ("Vinson", 4892, -78.5254, -85.6171, "AQ", "Ellsworth", "techo de la Antártida", 20, "Vinson Massif"),
]
def get(url):
    for a in range(6):
        try:
            time.sleep(1.5)
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except Exception as e:
            print("retry", getattr(e, "code", e), flush=True); time.sleep(20 * (a + 1))
    return {}
def wd(**p): return get("https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(dict(p, format="json")))
def dist(a, b, c, d): return math.hypot((b - d) * 111.32 * math.cos(math.radians(a)), (a - c) * 110.95)
out = []
for (nm, ele, lat, lon, cc, rng, sub, win, en) in W:
    ids = [x["id"] for x in wd(action="wbsearchentities", search=en, language="en", limit=7).get("search", [])]
    ents = wd(action="wbgetentities", ids="|".join(ids), props="claims|sitelinks").get("entities", {}) if ids else {}
    best = None
    for q in ids:
        e = ents.get(q, {}); c = e.get("claims", {}).get("P625")
        if not c or "datavalue" not in c[0]["mainsnak"]: continue
        v = c[0]["mainsnak"]["datavalue"]["value"]
        d = dist(lat, lon, v["latitude"], v["longitude"])
        if d < 12 and (best is None or d < best[0]): best = (d, q, v["latitude"], v["longitude"], e)
    rec = dict(name=nm, ele=ele, lat=lat, lon=lon, cc=cc, range=rng, sub=sub, win=win, qid=None)
    if best:
        rec.update(qid=best[1], lat=best[2], lon=best[3])
        cl = best[4]["claims"]
        rec["p18"] = [c["mainsnak"]["datavalue"]["value"] for c in cl.get("P18", []) if "datavalue" in c["mainsnak"]]
        rec["p373"] = next((c["mainsnak"]["datavalue"]["value"] for c in cl.get("P373", []) if "datavalue" in c["mainsnak"]), None)
        rec["sites"] = {k: v["title"] for k, v in best[4].get("sitelinks", {}).items() if k in ("eswiki", "enwiki", "frwiki")}
    print(nm, rec["qid"], round(best[0], 2) if best else "-", flush=True)
    out.append(rec)
json.dump(out, open(os.path.join(HERE, "world_peaks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("total", len(out), "sin qid", [r["name"] for r in out if not r["qid"]])
