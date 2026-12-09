"""Logo de Cimas en pixel art de 8 bits: un excursionista saltando por la ladera
para llegar a la bandera de la cima. Se dibuja en una rejilla pequeña y se amplía sin suavizar."""
import os
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(OUT), "web")

CIELO = (92, 148, 252)
NUBE, NUBE_SOMBRA = (252, 252, 252), (188, 212, 252)
MONTE, MONTE_OSCURO, MONTE_BORDE = (152, 104, 64), (112, 72, 40), (60, 36, 20)
NIEVE, NIEVE_SOMBRA = (252, 252, 252), (200, 216, 236)
SUELO, SUELO_JUNTA = (200, 76, 12), (96, 32, 0)
MASTIL, BOLA, BANDERA, BANDERA_2 = (220, 220, 220), (252, 200, 40), (228, 40, 32), (252, 252, 252)
MONEDA, MONEDA_BRILLO, MONEDA_BORDE = (252, 188, 40), (252, 240, 160), (160, 96, 0)

# Excursionista mirando a la derecha, en pleno salto con el brazo hacia la bandera
PERSONAJE = [
    ".......S",
    "..OOO..J",
    ".OOOOOJ.",
    ".SSSSE..",
    ".SSSSS..",
    "BBJJJJ..",
    "BBJJJJ..",
    "BBJJJ...",
    ".PP.PP..",
    "PP...PP.",
    "KK....KK",
]
COLORES = {"O": (252, 116, 32), "S": (252, 196, 152), "E": (20, 20, 20), "J": (32, 120, 228),
           "B": (120, 72, 24), "P": (40, 48, 88), "K": (40, 24, 16)}
NUBE_FORMA = ["..XXX...", ".XXXXXX.", "XXXXXXXX", ".YYYYYY."]
MONEDA_FORMA = [".AA.", "ABBA", "ABCA", "ABCA", "ABBA", ".AA."]


def dibujar(ancho: int, alto: int, ox: int, oy: int) -> Image.Image:
    """Escena de 32x32 desplazada (ox, oy) dentro de un lienzo más grande (para el icono 'maskable')."""
    im = Image.new("RGB", (ancho, alto), CIELO)
    px = im.load()

    def pon(x, y, c):
        x, y = x + ox, y + oy
        if 0 <= x < ancho and 0 <= y < alto:
            px[x, y] = c

    def sprite(forma, x0, y0, colores):
        for y, fila in enumerate(forma):
            for x, ch in enumerate(fila):
                if ch in colores:
                    pon(x0 + x, y0 + y, colores[ch])

    sprite(NUBE_FORMA, 1, 2, {"X": NUBE, "Y": NUBE_SOMBRA})
    sprite(NUBE_FORMA, 26, 4, {"X": NUBE, "Y": NUBE_SOMBRA})

    # Montaña: cima en (23, 10), laderas a 45 grados hasta el suelo (fila 28)
    cima_x, cima_y, suelo_y = 23, 10, 28
    for x in range(-ox, ancho - ox):
        arriba = cima_y + abs(x - cima_x)
        for y in range(arriba, suelo_y):
            if y == arriba:
                c = MONTE_BORDE
            elif y - cima_y < 4:
                c = NIEVE if x <= cima_x else NIEVE_SOMBRA
            elif (x + y) % 5 == 0 and y > arriba + 1:
                c = MONTE_OSCURO
            else:
                c = MONTE if x <= cima_x else MONTE_OSCURO
            pon(x, y, c)
    # Borde de la nieve en zigzag
    for x in range(cima_x - 4, cima_x + 5):
        y = cima_y + 4 + (x % 2)
        if y > cima_y + abs(x - cima_x):
            pon(x, y, NIEVE_SOMBRA if x > cima_x else NIEVE)

    # Mástil y bandera en la cima
    for y in range(2, cima_y):
        pon(cima_x, y, MASTIL)
    pon(cima_x, 1, BOLA)
    for y, largo in enumerate([5, 5, 4, 3, 2, 1]):  # banderín triangular
        for x in range(largo):
            pon(cima_x - 1 - x, 2 + y, BANDERA_2 if y == 0 else BANDERA)

    # Suelo de ladrillos
    for y in range(suelo_y, alto - oy):
        for x in range(-ox, ancho - ox):
            fila = (y - suelo_y) % 2
            junta = y % 2 == 1 or (x + (2 if fila else 0)) % 4 == 0
            pon(x, y, SUELO_JUNTA if junta else SUELO)

    # Moneda y personaje saltando junto a la ladera
    sprite(MONEDA_FORMA, 14, 3, {"A": MONEDA_BORDE, "B": MONEDA, "C": MONEDA_BRILLO})
    sprite(PERSONAJE, 6, 9, COLORES)
    for x, y in ((6, 22), (8, 23)):  # polvo del salto
        pon(x, y, NUBE)
    return im


def grande(im: Image.Image, lado: int) -> Image.Image:
    return im.resize((lado, lado), Image.NEAREST)


if __name__ == "__main__":
    escena = dibujar(32, 32, 0, 0)
    grande(escena, 1024).save(os.path.join(OUT, "logo-pixel-1024.png"))
    grande(escena, 512).save(os.path.join(WEB, "icon-512.png"))
    grande(escena, 192).save(os.path.join(WEB, "icon-192.png"))
    for nombre in ("apple-touch-icon.png", "apple-touch-icon-precomposed.png"):
        grande(escena, 180).save(os.path.join(WEB, nombre))
    # Android puede recortar un círculo: la escena va al 80 % con cielo y suelo alrededor
    grande(dibujar(40, 40, 4, 4), 512).save(os.path.join(WEB, "icon-maskable-512.png"))
    print("hecho")
