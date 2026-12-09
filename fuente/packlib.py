"""Empaqueta relieve + imagen en un único .txt: línea 1 cabecera JSON, línea 2 relieve (gzip, base64), línea 3 JPEG base64."""
import base64, gzip, io, json, os
import numpy as np
from PIL import Image, ImageEnhance

def dem_bytes(g, scale):
    q = np.clip(np.round(np.maximum(g, 0) / scale), 0, 65535).astype(np.uint16)
    d = q.copy()
    d[:, 1:] = (q[:, 1:].astype(np.int32) - q[:, :-1].astype(np.int32)) & 0xFFFF
    return gzip.compress(d.astype("<u2").tobytes(), 9)

def jpeg_bytes(rgb, size, q=82, contrast=1.12, color=1.12, bright=1.04):
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)) if not isinstance(rgb, Image.Image) else rgb
    if im.size != size: im = im.resize(size, Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(color)
    im = ImageEnhance.Brightness(im).enhance(bright)
    b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True, progressive=True); return b.getvalue()

def write_pack(path, header, dem_gz, jpg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii") as f:
        f.write(json.dumps(header, separators=(",", ":")) + "\n")
        f.write(base64.b64encode(dem_gz).decode() + "\n")
        f.write(base64.b64encode(jpg).decode())
