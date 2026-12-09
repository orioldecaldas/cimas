import json, os, math
from PIL import Image, ImageOps, ImageEnhance
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
chosen = json.load(open(SP + r"\photo_chosen.json", encoding="utf-8"))
meta = json.load(open(SP + r"\peaks_meta.json", encoding="utf-8"))["peaks"]
order = [p["id"] for p in meta if p["id"] in chosen]
CW, CH, COLS, ROWS = 480, 360, 6, 6
per = COLS * ROWS
sheets = []; pmap = {}
for s in range(math.ceil(len(order) / per)):
    sheet = Image.new("RGB", (CW * COLS, CH * ROWS), (20, 30, 40))
    for i, pid in enumerate(order[s * per:(s + 1) * per]):
        im = Image.open(os.path.join(SP, "ph", pid + ".jpg")).convert("RGB")
        # recorte 4:3; en fotos verticales se prioriza la parte alta (donde suele estar la cima)
        im = ImageOps.fit(im, (CW, CH), Image.LANCZOS, centering=(0.5, 0.38 if im.height > im.width else 0.5))
        im = ImageEnhance.Contrast(im).enhance(1.04)
        sheet.paste(im, ((i % COLS) * CW, (i // COLS) * CH))
        c = chosen[pid]
        pmap[pid] = dict(s=s, i=i, a=c["artist"], l=c["lic"], u=c["page"])
    name = f"photos_{s}.jpg"
    sheet.save(os.path.join(SP, "site", name), "JPEG", quality=82, optimize=True, progressive=True)
    sheets.append(name)
json.dump(dict(map=pmap, photo=dict(sheets=sheets, cols=COLS, rows=ROWS)), open(SP + r"\photo_map.json", "w", encoding="utf-8"), ensure_ascii=False)
print(sheets, len(pmap), [os.path.getsize(os.path.join(SP, "site", n)) // 1024 for n in sheets], "KB")
