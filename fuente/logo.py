"""Logo de Cimas con el mismo estilo que los otros iconos del usuario:
fondo oscuro con viñeta azul-morada, un objeto 3D brillante, neón y reflejo."""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 1024
OUT = os.path.dirname(os.path.abspath(__file__))

def radial(size, c0, c1, center, radius):
    w, h = size
    im = Image.new("RGB", size)
    px = im.load()
    for y in range(h):
        for x in range(w):
            d = min(1.0, math.hypot(x - center[0], y - center[1]) / radius)
            d = d ** 1.15
            px[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * d) for i in range(3))
    return im

def glow(layer, r):
    return layer.filter(ImageFilter.GaussianBlur(r))

def add(base, layer):
    return ImageChops.add(base, layer)

# 1) fondo
small = radial((256, 256), (36, 46, 92), (6, 7, 14), (100, 85), 230)
bg = small.resize((S, S), Image.BICUBIC)
tint = radial((256, 256), (40, 18, 60), (0, 0, 0), (200, 190), 160).resize((S, S), Image.BICUBIC)
bg = add(bg, tint.point(lambda v: int(v * 0.6)))

cx, base_y = S // 2, 700

# 2) pedestal con aro de neón dorado
ped = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(ped)
d.ellipse([cx - 300, base_y - 40, cx + 300, base_y + 70], fill=(18, 20, 28, 255))
d.ellipse([cx - 300, base_y - 60, cx + 300, base_y + 50], fill=(30, 33, 44, 255))
d.ellipse([cx - 290, base_y - 56, cx + 290, base_y + 44], fill=(12, 13, 19, 255))
ring = Image.new("RGB", (S, S), 0)
rd = ImageDraw.Draw(ring)
rd.ellipse([cx - 380, base_y - 70, cx + 380, base_y + 90], outline=(255, 200, 110), width=7)
rd.ellipse([cx - 296, base_y - 58, cx + 296, base_y + 48], outline=(255, 190, 100), width=4)

# 3) montaña low-poly (dos picos), luz desde la izquierda
L = (-0.6, -0.5, 0.62)
def shade(poly, col, k):
    return tuple(int(c * k) for c in col)
mtn = Image.new("RGBA", (S, S), (0, 0, 0, 0))
md = ImageDraw.Draw(mtn)
top = (cx + 30, 210)          # cima principal
top2 = (cx - 190, 395)        # pico secundario
ground = base_y - 18
facets = [
    # pico secundario
    ([(cx - 330, ground), top2, (cx - 150, ground)], (70, 92, 130), 1.00),
    ([top2, (cx - 60, ground), (cx - 150, ground)], (70, 92, 130), 0.55),
    # cara izquierda iluminada del principal
    ([(cx - 170, ground), top, (cx - 40, 470)], (82, 110, 155), 1.05),
    ([(cx - 170, ground), (cx - 40, 470), (cx + 10, ground)], (74, 98, 140), 0.85),
    ([top, (cx + 20, 520), (cx - 40, 470)], (90, 118, 165), 0.95),
    # cara derecha en sombra
    ([top, (cx + 300, ground), (cx + 120, 500)], (44, 58, 92), 0.95),
    ([top, (cx + 120, 500), (cx + 20, 520)], (52, 68, 105), 0.85),
    ([(cx + 20, 520), (cx + 120, 500), (cx + 300, ground), (cx + 10, ground)], (40, 52, 84), 0.9),
    ([(cx - 40, 470), (cx + 20, 520), (cx + 10, ground)], (60, 80, 120), 0.8),
]
for poly, col, k in facets:
    md.polygon(poly, fill=shade(poly, col, k) + (255,))
# nieve
snow = [
    ([top, (cx - 40, 330), (cx - 5, 318), (cx + 18, 352), (cx + 52, 300)], (236, 243, 250)),
    ([top, (cx + 52, 300), (cx + 85, 335), (cx + 110, 318)], (176, 196, 222)),
    ([top2, (cx - 232, 450), (cx - 205, 440), (cx - 185, 462), (cx - 160, 438)], (226, 236, 246)),
]
for poly, col in snow:
    md.polygon(poly, fill=col + (255,))
# canto iluminado (rim light cian)
rim = Image.new("RGB", (S, S), 0)
rr = ImageDraw.Draw(rim)
rr.line([(cx - 170, ground), top], fill=(120, 230, 255), width=5)
rr.line([(cx - 330, ground), top2], fill=(120, 230, 255), width=4)
rr.line([top, (cx + 300, ground)], fill=(160, 110, 255), width=3)

# 4) banderín GR en la cima
flag = Image.new("RGBA", (S, S), (0, 0, 0, 0))
fd = ImageDraw.Draw(flag)
fd.line([top, (top[0], top[1] - 120)], fill=(245, 247, 250, 255), width=8)
fx, fy = top[0] + 4, top[1] - 120
fd.polygon([(fx, fy), (fx + 92, fy + 10), (fx + 92, fy + 32), (fx, fy + 26)], fill=(245, 247, 250, 255))
fd.polygon([(fx, fy + 26), (fx + 92, fy + 32), (fx + 92, fy + 56), (fx, fy + 54)], fill=(232, 52, 44, 255))
fglow = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(fglow).polygon([(fx, fy + 22), (fx + 96, fy + 28), (fx + 96, fy + 60), (fx, fy + 58)], fill=(255, 70, 60))

# composición
img = bg.convert("RGBA")
# sombra de la montaña sobre el pedestal
sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sh).ellipse([cx - 330, base_y - 40, cx + 330, base_y + 20], fill=(0, 0, 0, 170))
img.alpha_composite(ped)
img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
rgb = img.convert("RGB")
rgb = add(rgb, glow(ring, 26).point(lambda v: int(v * 1.6)))
rgb = add(rgb, glow(ring, 6))
rgb = add(rgb, ring)
img = rgb.convert("RGBA")
# halo azul detrás de la montaña
halo = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(halo).ellipse([cx - 260, 170, cx + 300, 640], fill=(40, 70, 140))
img = add(img.convert("RGB"), glow(halo, 90)).convert("RGBA")
# reflejo de la montaña en el pedestal (invertido, tenue)
refl = mtn.transpose(Image.FLIP_TOP_BOTTOM)
off = (ground * 2) - S
refl2 = Image.new("RGBA", (S, S), (0, 0, 0, 0)); refl2.alpha_composite(refl, (0, off))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx - 290, base_y - 56, cx + 290, base_y + 44], fill=70)
refl2.putalpha(ImageChops.multiply(refl2.getchannel("A"), mask))
img.alpha_composite(refl2.filter(ImageFilter.GaussianBlur(3)))
img.alpha_composite(mtn)
rgb = img.convert("RGB")
rgb = add(rgb, glow(rim, 14))
rgb = add(rgb, rim.point(lambda v: int(v * 0.7)))
img = rgb.convert("RGBA")
img.alpha_composite(flag)
rgb = add(img.convert("RGB"), glow(fglow, 22).point(lambda v: int(v * 0.8)))
# pequeños destellos de estrellas
st = Image.new("RGB", (S, S), 0); sd = ImageDraw.Draw(st)
for (x, y, r) in [(170, 170, 3), (820, 140, 2), (900, 330, 2), (120, 420, 2), (700, 90, 2), (300, 110, 2)]:
    sd.ellipse([x - r, y - r, x + r, y + r], fill=(200, 215, 255))
rgb = add(rgb, glow(st, 2)); rgb = add(rgb, st)

for size, name in [(1024, "logo-1024.png"), (512, "icon-512.png"), (180, "apple-touch-icon.png"), (192, "icon-192.png"), (96, "logo-96.png")]:
    rgb.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, name), optimize=True)
print("ok")
