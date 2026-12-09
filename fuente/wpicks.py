"""Descarga las fotos elegidas de los picos del mundo y rehace las hojas de fotos (España + mundo)."""
import json, os, math, time, hashlib, urllib.request, urllib.error
from PIL import Image, ImageOps, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__))
SPD = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
PICK = {
 "w-everest": 4, "w-k2": 8, "w-kangchenjunga": 2, "w-lhotse": 0, "w-makalu": 7, "w-cho-oyu": 0,
 "w-dhaulagiri": 2, "w-manaslu": 0, "w-nanga-parbat": 0, "w-annapurna-i": 0, "w-gasherbrum-i": 1, "w-broad-peak": 5,
 "w-gasherbrum-ii": 0, "w-shishapangma": 1, "w-ama-dablam": 7, "w-kailash": 5, "w-aconcagua": 1, "w-ojos-del-salado": 6,
 "w-huascaran": 5, "w-illimani": 7, "w-chimborazo": 3, "w-alpamayo": 1, "w-cotopaxi": 0, "w-fitz-roy": 2,
 "w-denali": 0, "w-monte-logan": 0, "w-pico-de-orizaba": 0, "w-monte-whitney": 0, "w-monte-rainier": 1, "w-kilimanjaro": 0,
 "w-monte-kenia": 1, "w-toubkal": 2, "w-elbrus": 1, "w-ararat": 3, "w-damavand": 4, "w-mont-blanc": 1,
 "w-monte-rosa": 9, "w-cervino": 3, "w-eiger": 0, "w-grossglockner": 6, "w-triglav": 4, "w-etna": 1,
 "w-olimpo": 1, "w-ben-nevis": 1, "w-galdh-piggen": 1, "w-monte-fuji": 0, "w-kinabalu": 0,
 "w-aoraki": 8, "w-kosciuszko": 3,
}
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project" + ("; " + os.environ["CIMAS_CONTACT"] if os.environ.get("CIMAS_CONTACT") else "") + ")"}
cands = json.load(open(os.path.join(H, "world_photo_cands.json"), encoding="utf-8"))
chosen = json.load(open(os.path.join(SPD, "photo_chosen.json"), encoding="utf-8"))   # España
phdir = os.path.join(SPD, "ph")
for pid, k in PICK.items():
    c = cands[pid][k]
    chosen[pid] = dict(file=c["file"], artist=c.get("artist", ""), lic=c.get("lic", ""), page=c.get("page", ""))
    fn = os.path.join(phdir, pid + ".jpg")
    if os.path.exists(fn): continue
    data = None
    for a in range(3):
        try:
            data = urllib.request.urlopen(urllib.request.Request(c["thumb"].replace("/900px-", "/800px-"), headers=UA), timeout=60).read(); break
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, pid, flush=True)
            if e.code == 429: break
            time.sleep(3)
        except Exception: time.sleep(3)
    if not data:
        src = os.path.join(SPD, "pc", hashlib.md5(c["file"].encode()).hexdigest() + ".jpg")
        if os.path.exists(src): data = open(src, "rb").read(); print("miniatura 330px", pid, flush=True)
    if data: open(fn, "wb").write(data)
    time.sleep(2)
json.dump(chosen, open(os.path.join(H, "photo_chosen_all.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# hojas de fotos para todos los picos (orden: España, luego mundo)
es = json.load(open(os.path.join(H, "peaks_meta.json"), encoding="utf-8"))["peaks"]
wm = json.load(open(os.path.join(H, "world_meta.json"), encoding="utf-8"))
order = [p["id"] for p in es + wm if p["id"] in chosen and os.path.exists(os.path.join(phdir, p["id"] + ".jpg"))]
CW, CH, COLS, ROWS = 480, 360, 6, 6
per = COLS * ROWS; sheets = []; pmap = {}
for s in range(math.ceil(len(order) / per)):
    sheet = Image.new("RGB", (CW * COLS, CH * ROWS), (20, 30, 40))
    for i, pid in enumerate(order[s * per:(s + 1) * per]):
        im = Image.open(os.path.join(phdir, pid + ".jpg")).convert("RGB")
        im = ImageOps.fit(im, (CW, CH), Image.LANCZOS, centering=(0.5, 0.38 if im.height > im.width else 0.5))
        sheet.paste(ImageEnhance.Contrast(im).enhance(1.04), ((i % COLS) * CW, (i // COLS) * CH))
        c = chosen[pid]; pmap[pid] = dict(s=s, i=i, a=c["artist"], l=c["lic"], u=c["page"])
    name = f"photos_{s}.jpg"
    sheet.save(os.path.join(H, "site", name), "JPEG", quality=82, optimize=True, progressive=True); sheets.append(name)
json.dump(dict(map=pmap, photo=dict(sheets=sheets, cols=COLS, rows=ROWS)), open(os.path.join(H, "photo_map.json"), "w", encoding="utf-8"), ensure_ascii=False)
small = [p for p in pmap if Image.open(os.path.join(phdir, p + ".jpg")).width < 600]
print("fotos", len(pmap), "hojas", sheets, "baja resolución:", small)
