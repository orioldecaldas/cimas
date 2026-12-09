"""Cimas extra del mundo (Wikidata vía QLever, wd_peaks.tsv) -> lite.json
Formato de cada cima: [qid_num, nombre, altitud, lat, lon, país ISO, mapa ('es'|'ic'|'gl')]
Se quedan las más conocidas de cada celda de 1°x1° para que en cualquier zona haya cimas, sin pasarse de tamaño."""
import json, os, re, math, sys
H = os.path.dirname(os.path.abspath(__file__))
PER_CELL = int(sys.argv[1]) if len(sys.argv) > 1 else 6
rows = {}
for ln in open(os.path.join(H, "wd_peaks.tsv"), encoding="utf-8").read().splitlines()[1:]:
    c = ln.split("\t")
    if len(c) < 7 or "entity/Q" in c[1]: continue   # coordenadas de otro astro (Marte, la Luna…)
    m = re.search(r"POINT\(([-\d.eE]+) ([-\d.eE]+)\)", c[1], re.I)
    if not m: continue
    q = int(c[0].rsplit("Q", 1)[1].rstrip(">"))
    lon, lat, ele, sl = float(m.group(1)), float(m.group(2)), float(c[2]), int(c[3])
    lab = lambda s: re.match(r'"(.*)"@', s).group(1).replace('\\"', '"') if s.startswith('"') else None
    name = lab(c[4]) or lab(c[5])
    if name: name = re.sub(r"\s*\([^)]*\)$", "", name).strip()   # «Pico del Infierno (Pirineos)» -> «Pico del Infierno»
    cc = c[6].strip().strip('"') if len(c) > 6 else ""
    if not name or not (-85 < lat < 85) or not (300 <= ele <= 8850) or re.fullmatch(r"Q\d+", name): continue
    if q not in rows or sl > rows[q][5]: rows[q] = [q, name, round(ele), round(lat, 5), round(lon, 5), sl, cc[:2]]
print("cimas válidas", len(rows))
# fuera las que ya están en la app (a menos de 1,5 km de una cima con maqueta)
cur = json.load(open(os.path.join(H, "peaks_meta.json"), encoding="utf-8"))["peaks"] + json.load(open(os.path.join(H, "world_meta.json"), encoding="utf-8"))
def near(a, b): return math.hypot((a[4] - b["lon"]) * 111.32 * math.cos(math.radians(a[3])), (a[3] - b["lat"]) * 110.95) < 1.5
cells = {}
for r in rows.values():
    if any(abs(r[3] - p["lat"]) < 0.02 and near(r, p) for p in cur): continue
    cells.setdefault((math.floor(r[3]), math.floor(r[4])), []).append(r)
W = json.load(open(os.path.join(H, "site", "world.json")))
def which(lat, lon):
    for k in ("ic", "es"):
        o = W[k]["ov"]
        if o[0] <= lon <= o[1] and o[2] <= lat <= o[3]: return k
    return "gl"
out = []
for (la, lo), rs in cells.items():
    rs.sort(key=lambda r: (-r[5], -r[2]))
    # en España, Andorra y los mapas de la Península y Canarias van todas; en el resto del mundo, las más conocidas
    keep = [r for r in rs if r[6] in ("ES", "AD") or which(r[3], r[4]) != "gl"]
    keep += [r for r in rs[:PER_CELL] if r not in keep]
    # en zonas de montaña, además, la más alta de la celda aunque sea menos conocida
    hi = max(rs, key=lambda r: r[2])
    if hi not in keep: keep.append(hi)
    for r in keep: out.append([r[0], r[1], r[2], r[3], r[4], r[6], which(r[3], r[4])])
out.sort(key=lambda r: -r[2])
json.dump(out, open(os.path.join(H, "lite.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
from collections import Counter
print("elegidas", len(out), "bytes", os.path.getsize(os.path.join(H, "lite.json")), Counter(r[6] for r in out))
