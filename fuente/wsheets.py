import json, os, sys, hashlib, math
from PIL import Image, ImageDraw, ImageFont
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
meta = [p for p in json.load(open(r"C:\Users\usuario\Escritorio\cimas\fuente\world_meta.json", encoding="utf-8")) if p["id"] != "w-vinson"]
cands = json.load(open(r"C:\Users\usuario\Escritorio\cimas\fuente\world_photo_cands.json", encoding="utf-8"))
only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
per = int(sys.argv[1]) if len(sys.argv) > 1 else 5
TW, TH, N = 200, 140, 10
try: F = ImageFont.truetype("arialbd.ttf", 18); f2 = ImageFont.truetype("arial.ttf", 13)
except: F = f2 = ImageFont.load_default()
peaks = [p for p in meta if (only is None or p["id"] in only)]
os.makedirs(SP + r"\sheets", exist_ok=True)
for s in range(math.ceil(len(peaks) / per)):
    grp = peaks[s * per:(s + 1) * per]
    im = Image.new("RGB", (N * (TW + 4) + 4, len(grp) * (TH + 30) + 4), (25, 25, 25))
    d = ImageDraw.Draw(im)
    for r, p in enumerate(grp):
        y = 4 + r * (TH + 30)
        d.text((6, y), f"{p['id']}  â€”  {p['name']} {p['ele']} m", fill=(255, 220, 120), font=F)
        for k, c in enumerate(cands.get(p["id"], [])[:N]):
            fn = os.path.join(SP, "pc", hashlib.md5(c["file"].encode()).hexdigest() + ".jpg")
            x = 4 + k * (TW + 4)
            try:
                t = Image.open(fn).convert("RGB"); t.thumbnail((TW, TH)); im.paste(t, (x, y + 24))
            except Exception: d.rectangle([x, y + 24, x + TW, y + 24 + TH], outline=(90, 0, 0))
            d.rectangle([x, y + 24, x + 22, y + 42], fill=(0, 0, 0)); d.text((x + 5, y + 25), str(k), fill=(255, 255, 255), font=f2)
    im.save(os.path.join(SP, "sheets", f"w{s:02d}.jpg"), quality=80)
print("sheets", math.ceil(len(peaks) / per))

