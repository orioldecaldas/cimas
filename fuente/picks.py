import json, os, sys, time, hashlib, urllib.request, urllib.error
from PIL import Image, ImageOps, ImageEnhance
SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
PICK = {
 "la-mola": 1, "turo-de-l-home": 0, "les-agudes": 1, "taga": 7, "cogullo-d-estela": 0, "pedraforca": 0,
 "pic-vulturo": 4, "pic-de-la-dona": 0, "torreneules": 0, "bastiments": 4, "puigmal": 3, "sant-jeroni": 7,
 "montcau": 4, "matagalls": 0, "costabona": 7, "gra-de-fajol": 1, "puigllancada": 0, "puigpedros": 2,
 "tossa-plana-de-lles": 4, "pica-d-estats": 0, "montardo": 0, "comaloforno": 1, "besiberri-nord": 0, "gran-encantat": 0,
 "tuc-de-mulleres": 0, "turbon": 0, "montsec-d-ares": 0, "puig-major": 0, "aneto": 0, "posets": 3,
 "monte-perdido": 1, "cilindro-de-marbore": 6, "perdiguero": 5, "balaitus": 5, "cotiella": 8, "collarada": 0,
 "bisaurin": 1, "mesa-de-los-tres-reyes": 0, "moncayo": 0, "torrecerredo": 1, "picu-urriellu": 1, "pena-santa-de-castilla": 3,
 "pena-vieja": 4, "pena-prieta": 0, "curavacas": 0, "pena-ubina": 4, "aitxuri": 1, "gorbea": 1,
 "teleno": 2, "penalara": 2, "almanzor": 1, "pico-de-urbion": 7, "penyagolosa": 1,
 "la-sagra": 3, "mulhacen": 1, "veleta": 2, "alcazaba": 5, "teide": 0, "comapedrosa": 3,
 "pic-de-l-estanyo": 4, "pic-de-medecourbe": 2, "pic-de-tristaina": 0, "pic-de-casamanya": 2, "pic-negre-d-envalira": 2, "vignemale": 0,
 "neouvielle": 3, "pic-du-midi-de-bigorre": 0, "pic-du-midi-d-ossau": 0, "pic-carlit": 0, "canigo": 3, "roque-de-los-muchachos": 2,
 "monte-san-lorenzo": 1, "pico-del-lobo": 5, "magina": 2, "maroma": 6, "morron-de-la-agujereada": 2,
 "torrecilla": 0, "canchal-de-la-ceja": 1, "javalambre": 5, "pic-de-mauberme": 0, "tozal-de-guara": 0,
 "pico-catoute": 0, "cuina": 0, "castro-valnera": 1, "villuercas": 0, "mont-roig": 1, "malpaso": 0,
 "calar-alto": 0, "cabeza-de-manzaneda": 0, "caro": 0, "pena-trevinca": 1, "alto-de-garajonay": 0,
 "el-torreon": 0, "morron-de-la-lagunilla": 0, "reajo-alto": 0, "el-cuchillon": 0, "chullo": 1, "mont-valier": 5,
 "humion": 1, "larrasa": 0, "formigueiros": 1, "arbizon": 1, "cerro-de-la-escusa": 0, "san-millan": 0, "tossal-de-la-baltasana": 1,
}
UA = {"User-Agent": "CimasPeakViewer/1.0 (personal non-commercial project" + ("; " + os.environ["CIMAS_CONTACT"] if os.environ.get("CIMAS_CONTACT") else "") + ")"}
cands = json.load(open(SP + r"\photo_cands.json", encoding="utf-8"))
os.makedirs(SP + r"\ph", exist_ok=True)
chosen = {}
for pid, k in PICK.items():
    c = cands[pid][k]
    chosen[pid] = dict(file=c["file"], artist=c.get("artist", ""), lic=c.get("lic", ""), page=c.get("page", ""))
    fn = os.path.join(SP, "ph", pid + ".jpg")
    if os.path.exists(fn): continue
    url = c["thumb"].replace("/900px-", "/800px-")
    data = None
    for a in range(3):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read(); break
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, pid, flush=True)
            if e.code == 429: break
            time.sleep(3)
        except Exception: time.sleep(3)
    if data: open(fn, "wb").write(data)
    else:   # usar la miniatura ya descargada
        src = os.path.join(SP, "pc", hashlib.md5(c["file"].encode()).hexdigest() + ".jpg")
        if os.path.exists(src): open(fn, "wb").write(open(src, "rb").read()); print("fallback 330px", pid, flush=True)
    time.sleep(2)
json.dump(chosen, open(SP + r"\photo_chosen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("chosen", len(chosen), "hi-res", sum(1 for p in chosen if Image.open(os.path.join(SP, "ph", p + ".jpg")).width >= 600))
