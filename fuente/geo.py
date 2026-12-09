import os, math, io, gzip, time, threading, urllib.request
import concurrent.futures as cf
import numpy as np
from PIL import Image, ImageEnhance

SP = r"C:\Users\usuario\AppData\Local\Temp\claude\c71430178023bd70\24d4087a-866a-4ca4-8429-859762dcfced\scratchpad"
SRC = {
    "dem": ("https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", "png"),
    "sat": ("https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2020_3857/default/g/{z}/{y}/{x}.jpg", "jpg"),
}
_lock = threading.Lock()
_mem = {}

def fetch(kind, z, x, y):
    url, ext = SRC[kind]
    d = os.path.join(SP, "tiles", kind, str(z))
    p = os.path.join(d, f"{x}_{y}.{ext}")
    if not os.path.exists(p):
        os.makedirs(d, exist_ok=True)
        data = None
        for a in range(5):
            try:
                data = urllib.request.urlopen(urllib.request.Request(url.format(z=z, x=x, y=y), headers={"User-Agent": "personal-peak-viewer/1.0"}), timeout=60).read()
                break
            except Exception as e:
                if getattr(e, "code", None) == 404: break
                time.sleep(2 + a * 3)
        if data is None:
            return None
        with open(p + ".tmp", "wb") as f: f.write(data)
        os.replace(p + ".tmp", p)
    return p

def load(kind, z, x, y):
    k = (kind, z, x, y)
    if k in _mem: return _mem[k]
    p = fetch(kind, z, x, y)
    if p is None:
        a = np.zeros((256, 256)) if kind == "dem" else np.full((256, 256, 3), 40.0)
    else:
        im = Image.open(p).convert("RGB")
        a = np.asarray(im).astype(np.float32)
        if kind == "dem":
            a = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    if len(_mem) > 3000: _mem.clear()
    _mem[k] = a
    return a

def px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - np.log(np.tan(np.radians(lat)) + 1 / np.cos(np.radians(lat))) / np.pi) / 2 * n
    return x, y

def sample(kind, z, lons, lats, threads=6):
    """lons: 1D (W), lats: 1D (H, north->south). returns HxW (dem) or HxWx3 (sat), bilinear."""
    LON, LAT = np.meshgrid(lons, lats)
    X, Y = px(LON, LAT, z)
    tx0, ty0 = int(X.min() // 256), int(Y.min() // 256)
    tx1, ty1 = int(X.max() // 256), int(Y.max() // 256)
    need = [(x, y) for x in range(tx0, tx1 + 1) for y in range(ty0, ty1 + 1)]
    with cf.ThreadPoolExecutor(threads) as ex:
        list(ex.map(lambda t: fetch(kind, z, *t), need))
    W = (tx1 - tx0 + 1) * 256; H = (ty1 - ty0 + 1) * 256
    mos = np.zeros((H, W) if kind == "dem" else (H, W, 3), np.float32)
    for (x, y) in need:
        mos[(y - ty0) * 256:(y - ty0 + 1) * 256, (x - tx0) * 256:(x - tx0 + 1) * 256] = load(kind, z, x, y)
    fx = X - tx0 * 256 - 0.5; fy = Y - ty0 * 256 - 0.5
    x0 = np.clip(np.floor(fx).astype(int), 0, W - 2); y0 = np.clip(np.floor(fy).astype(int), 0, H - 2)
    dx = np.clip(fx - x0, 0, 1); dy = np.clip(fy - y0, 0, 1)
    if kind == "sat":
        dx = dx[..., None]; dy = dy[..., None]
    return (mos[y0, x0] * (1 - dx) * (1 - dy) + mos[y0, x0 + 1] * dx * (1 - dy)
            + mos[y0 + 1, x0] * (1 - dx) * dy + mos[y0 + 1, x0 + 1] * dx * dy)

def save_dem(path, g):
    """uint16 decimetres, row-wise delta (mod 2^16), gzip."""
    q = np.clip(np.round(np.maximum(g, 0) * 10), 0, 65535).astype(np.uint16)
    d = q.copy()
    d[:, 1:] = (q[:, 1:].astype(np.int32) - q[:, :-1].astype(np.int32)) & 0xFFFF
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(gzip.compress(d.astype("<u2").tobytes(), 9))

def save_sat(path, rgb, size, q=82, contrast=1.12, color=1.18, bright=1.04):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    if im.size != size: im = im.resize(size, Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Brightness(im).enhance(bright)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "JPEG", quality=q, optimize=True, progressive=True)
