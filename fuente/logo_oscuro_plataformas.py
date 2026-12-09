"""Logo de Cimas con el estilo oscuro y fino de los otros iconos (fondo con viñeta, objeto 3D
brillante, aro de neón dorado y reflejo), con motivos de videojuego de plataformas:
una escalera de bloques de ladrillo que sube hasta el mástil con la bandera, y una moneda."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 1024
OUT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(OUT), "web")


def radial(size, c0, c1, center, radius):
    w, h = size
    im = Image.new("RGB", size)
    px = im.load()
    for y in range(h):
        for x in range(w):
            d = min(1.0, math.hypot(x - center[0], y - center[1]) / radius) ** 1.15
            px[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * d) for i in range(3))
    return im


def glow(layer, r):
    return layer.filter(ImageFilter.GaussianBlur(r))


def add(base, layer):
    return ImageChops.add(base, layer)


# 1) Fondo oscuro con viñeta azul-morada
bg = radial((256, 256), (36, 46, 92), (6, 7, 14), (100, 85), 230).resize((S, S), Image.BICUBIC)
tint = radial((256, 256), (40, 18, 60), (0, 0, 0), (200, 190), 160).resize((S, S), Image.BICUBIC)
bg = add(bg, tint.point(lambda v: int(v * 0.6)))

cx, base_y = S // 2, 720

# 2) Pedestal con aro de neón dorado
ped = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(ped)
d.ellipse([cx - 300, base_y - 40, cx + 300, base_y + 70], fill=(18, 20, 28, 255))
d.ellipse([cx - 300, base_y - 60, cx + 300, base_y + 50], fill=(30, 33, 44, 255))
d.ellipse([cx - 290, base_y - 56, cx + 290, base_y + 44], fill=(12, 13, 19, 255))
ring = Image.new("RGB", (S, S), 0)
rd = ImageDraw.Draw(ring)
rd.ellipse([cx - 380, base_y - 70, cx + 380, base_y + 90], outline=(255, 200, 110), width=7)
rd.ellipse([cx - 296, base_y - 58, cx + 296, base_y + 48], outline=(255, 190, 100), width=4)

# 3) Escalera de bloques 3D (cara frontal, superior y lateral), luz desde arriba a la izquierda
B, DX, DY = 104, 30, -24          # lado del bloque y profundidad
x0 = cx - 2 * B - 10
suelo = base_y - 12
bloques = Image.new("RGBA", (S, S), (0, 0, 0, 0))
bd = ImageDraw.Draw(bloques)
bordes = Image.new("RGB", (S, S), 0)     # cantos que brillan
ed = ImageDraw.Draw(bordes)
FRENTE, ARRIBA, LADO, JUNTA = (196, 88, 34), (238, 150, 84), (120, 48, 18), (70, 24, 8)
alturas = [1, 2, 3, 4]
for col, alto in enumerate(alturas):
    for fila in range(alto):
        x, y = x0 + col * B, suelo - (fila + 1) * B
        es_tope = fila == alto - 1
        es_derecha = col == len(alturas) - 1
        if es_derecha:
            bd.polygon([(x + B, y), (x + B + DX, y + DY), (x + B + DX, y + B + DY), (x + B, y + B)], fill=LADO + (255,))
        if es_tope:
            bd.polygon([(x, y), (x + DX, y + DY), (x + B + DX, y + DY), (x + B, y)], fill=ARRIBA + (255,))
            ed.line([(x, y), (x + DX, y + DY), (x + B + DX, y + DY)], fill=(255, 210, 140), width=3)
        bd.rectangle([x, y, x + B, y + B], fill=FRENTE + (255,))
        # ladrillos: juntas horizontales y verticales alternas
        for k in (1, 2, 3):
            bd.line([(x, y + k * B // 4), (x + B, y + k * B // 4)], fill=JUNTA + (255,), width=4)
        for k in range(4):
            off = B // 4 if k % 2 else B // 2
            yy = y + k * B // 4
            bd.line([(x + off, yy), (x + off, yy + B // 4)], fill=JUNTA + (255,), width=4)
        bd.line([(x + 3, y + 3), (x + B - 3, y + 3)], fill=(250, 170, 110, 255), width=3)  # brillo arriba
        bd.rectangle([x, y, x + B, y + B], outline=JUNTA + (255,), width=3)
    # canto iluminado de la columna (cian a la izquierda, morado a la derecha)
    xa, ya = x0 + col * B, suelo - alto * B
    ed.line([(xa, ya), (xa, suelo)], fill=(120, 230, 255), width=4)
xr = x0 + len(alturas) * B
ed.line([(xr + DX, suelo - 4 * B + DY), (xr + DX, suelo + DY)], fill=(160, 110, 255), width=3)

# 4) Mástil con bola dorada y banderín rojo sobre el bloque más alto
cima_y = suelo - 4 * B + DY // 2
mx = x0 + 3 * B + B // 2 + DX // 2
mastil = Image.new("RGBA", (S, S), (0, 0, 0, 0))
md = ImageDraw.Draw(mastil)
md.rectangle([mx - 5, 110, mx + 5, cima_y], fill=(232, 236, 244, 255))
md.rectangle([mx - 5, 110, mx - 1, cima_y], fill=(255, 255, 255, 255))
md.ellipse([mx - 24, 72, mx + 24, 120], fill=(255, 196, 60, 255))
md.ellipse([mx - 14, 80, mx - 2, 92], fill=(255, 244, 190, 255))
bandera = [(mx - 6, 132), (mx - 160, 182), (mx - 6, 236)]
md.polygon(bandera, fill=(232, 52, 44, 255))
md.polygon([(mx - 6, 132), (mx - 160, 182), (mx - 6, 160)], fill=(255, 96, 80, 255))
brillo_bandera = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(brillo_bandera).polygon(bandera, fill=(255, 70, 60))
brillo_bola = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(brillo_bola).ellipse([mx - 26, 70, mx + 26, 122], fill=(255, 190, 60))

# 5) Moneda flotando sobre el primer escalón
moneda = Image.new("RGBA", (S, S), (0, 0, 0, 0))
cd = ImageDraw.Draw(moneda)
mcx, mcy = x0 + B // 2 + 8, suelo - B - 150
cd.ellipse([mcx - 46, mcy - 62, mcx + 46, mcy + 62], fill=(196, 124, 10, 255))
cd.ellipse([mcx - 36, mcy - 52, mcx + 36, mcy + 52], fill=(255, 196, 48, 255))
cd.rounded_rectangle([mcx - 9, mcy - 32, mcx + 9, mcy + 32], radius=8, fill=(255, 238, 160, 255))
brillo_moneda = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(brillo_moneda).ellipse([mcx - 50, mcy - 66, mcx + 50, mcy + 66], fill=(255, 170, 40))

# Composición
img = bg.convert("RGBA")
sombra = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(sombra).ellipse([cx - 300, base_y - 40, cx + 300, base_y + 20], fill=(0, 0, 0, 170))
img.alpha_composite(ped)
img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(18)))
rgb = img.convert("RGB")
rgb = add(rgb, glow(ring, 26).point(lambda v: int(v * 1.6)))
rgb = add(rgb, glow(ring, 6))
rgb = add(rgb, ring)
halo = Image.new("RGB", (S, S), 0)
ImageDraw.Draw(halo).ellipse([cx - 280, 200, cx + 300, 660], fill=(60, 50, 120))
rgb = add(rgb, glow(halo, 100))
img = rgb.convert("RGBA")
# reflejo de los bloques en el pedestal
refl = bloques.transpose(Image.FLIP_TOP_BOTTOM)
refl2 = Image.new("RGBA", (S, S), (0, 0, 0, 0))
refl2.alpha_composite(refl, (0, suelo * 2 - S))
mascara = Image.new("L", (S, S), 0)
ImageDraw.Draw(mascara).ellipse([cx - 290, base_y - 56, cx + 290, base_y + 44], fill=70)
refl2.putalpha(ImageChops.multiply(refl2.getchannel("A"), mascara))
img.alpha_composite(refl2.filter(ImageFilter.GaussianBlur(3)))
img.alpha_composite(bloques)
rgb = img.convert("RGB")
rgb = add(rgb, glow(bordes, 14))
rgb = add(rgb, bordes.point(lambda v: int(v * 0.6)))
rgb = add(rgb, glow(brillo_moneda, 40).point(lambda v: int(v * 0.7)))
rgb = add(rgb, glow(brillo_bandera, 26).point(lambda v: int(v * 0.6)))
rgb = add(rgb, glow(brillo_bola, 30).point(lambda v: int(v * 0.8)))
img = rgb.convert("RGBA")
img.alpha_composite(mastil)
img.alpha_composite(moneda)
rgb = img.convert("RGB")
# destellos de estrellas
st = Image.new("RGB", (S, S), 0)
sd = ImageDraw.Draw(st)
for x, y, r in [(150, 170, 3), (860, 150, 2), (900, 380, 2), (110, 430, 2), (560, 70, 2), (300, 100, 2)]:
    sd.ellipse([x - r, y - r, x + r, y + r], fill=(200, 215, 255))
rgb = add(rgb, glow(st, 2))
rgb = add(rgb, st)

rgb.save(os.path.join(OUT, "logo-oscuro-1024.png"), optimize=True)
for nombre, lado in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180),
                     ("apple-touch-icon-precomposed.png", 180)):
    rgb.resize((lado, lado), Image.LANCZOS).save(os.path.join(WEB, nombre), optimize=True)
# Android puede recortar un círculo: la escena al 84 % sobre el mismo fondo oscuro
maskable = bg.resize((512, 512), Image.LANCZOS)
maskable.paste(rgb.resize((430, 430), Image.LANCZOS), (41, 41))
maskable.save(os.path.join(WEB, "icon-maskable-512.png"), optimize=True)
print("hecho")
