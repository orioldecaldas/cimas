"""Logo de Cimas en pixel art detallado: un montañero propio de Cimas saltando ladera arriba
hacia la bandera de la cima. Rejilla de 48x48 ampliada sin suavizar."""
import os
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(OUT), "web")
N = 48

CIELO = (92, 148, 252)
C = {
    # Montañero: gorro naranja con pompón, gafas de sol, chaqueta verde, mochila y bastón
    "O": (252, 124, 24), "o": (196, 76, 8), "F": (252, 232, 120),
    "S": (252, 196, 152), "s": (212, 144, 104), "D": (28, 28, 48), "d": (92, 140, 220),
    "V": (40, 176, 96), "v": (16, 112, 56), "T": (120, 72, 24), "t": (80, 44, 12),
    "U": (88, 96, 120), "u": (56, 60, 84), "K": (100, 52, 20), "k": (60, 28, 8),
    "I": (200, 200, 210), "G": (232, 64, 40),
    # Escena
    "n": (252, 252, 252), "m": (188, 212, 252),
    "A": (160, 96, 0), "M": (252, 188, 40), "N": (252, 240, 160),
    "Z": (24, 120, 56), "z": (12, 72, 32), "X": (104, 64, 24),
    "W": (200, 76, 12), "w": (96, 32, 0), "y": (252, 156, 100), "Y": (252, 220, 60),
}
MONTANERO = [
    "......FF.........",
    ".....FFFF.....I..",
    "......OO......I..",
    "....OOOOOO....I..",
    "...OOoOOoOO...SS.",
    "...oooooooo..VV..",
    "...SSDDdDDS.VV...",
    "..sSSDDDDDSSV....",
    "..sSSSSSSSSS.....",
    "...SSSSsSSS......",
    "....SSSSSS.......",
    "..TTVVVVVVVV.....",
    ".TTTVVVGVVVVV....",
    ".TTTVVVVGVVVV....",
    ".TtTVVVVVVVV.....",
    ".tTTVVVVVVVV.....",
    "..ttUUUUUUUU.....",
    "....UUUU.UUUU....",
    "...UUUU...UUUU...",
    "..uUUU.....UUUu..",
    ".KKKKk.....kKKKK.",
    "KKKKKk......kKKKK",
]
NUBE = ["....nnnn....", "..nnnnnnnn..", ".nnnnnnnnnnn", "nnnnnnnnnnnn", ".mmmmmmmmmm."]
MONEDA = [".AAA.", "AMMMA", "AMNMA", "AMNMA", "AMNMA", "AMMMA", ".AAA."]
PINO = [
    "....ZZ....",
    "...ZZZz...",
    "..ZZZZzz..",
    "...ZZZz...",
    "..ZZZZZz..",
    ".ZZZZZZzz.",
    "..ZZZZZz..",
    ".ZZZZZZzz.",
    "ZZZZZZZZzz",
    "....XX....",
    "....XX....",
]
ESTRELLA = ["..Y..", ".YYY.", "YYYYY", ".YYY.", "Y...Y"]


def escena() -> Image.Image:
    im = Image.new("RGB", (N, N), CIELO)
    px = im.load()

    def pon(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            px[x, y] = c

    def sprite(forma, x0, y0):
        for y, fila in enumerate(forma):
            for x, ch in enumerate(fila):
                if ch in C:
                    pon(x0 + x, y0 + y, C[ch])

    sprite(NUBE, 2, 3)
    sprite(NUBE, 36, 21)

    # Montaña con nieve en la cima
    cima_x, cima_y, suelo_y = 35, 16, 41
    monte, monte_osc, borde = (172, 124, 76), (124, 84, 48), (56, 32, 16)
    for x in range(N):
        arriba = cima_y + abs(x - cima_x)
        for y in range(arriba, suelo_y):
            if y == arriba:
                c = borde
            elif y - cima_y < 6 - (x % 2):
                c = (252, 252, 252) if x <= cima_x else (200, 216, 236)
            elif (x * 3 + y) % 7 == 0:
                c = monte_osc
            else:
                c = monte if x <= cima_x else monte_osc
            pon(x, y, c)

    # Mástil con remate dorado y banderín rojo
    for y in range(3, cima_y):
        pon(cima_x, y, (220, 220, 220))
    for x, y in ((cima_x, 1), (cima_x - 1, 2), (cima_x, 2), (cima_x + 1, 2)):
        pon(x, y, C["M"])
    for y, largo in enumerate([8, 7, 6, 5, 4, 3, 2, 1]):
        for x in range(largo):
            pon(cima_x - 1 - x, 3 + y, (252, 252, 252) if y == 0 else C["G"])

    # Suelo de bloques
    for y in range(suelo_y, N):
        for x in range(N):
            fila = y - suelo_y
            junta = fila % 4 == 3 or (x + (4 if fila // 4 % 2 else 0)) % 8 == 7
            pon(x, y, C["w"] if junta else C["y"] if fila % 4 == 0 else C["W"])

    # Pino a la izquierda y bloque flotante con estrella
    sprite(PINO, 1, 30)
    for y in range(12, 20):
        for x in range(3, 11):
            borde_bloque = x in (3, 10) or y in (12, 19)
            pon(x, y, C["w"] if borde_bloque else C["W"])
    sprite(ESTRELLA, 5, 14)

    sprite(MONEDA, 22, 5)
    sprite(MONTANERO, 13, 15)
    for x, y in ((11, 38), (13, 39), (10, 40)):  # polvo del salto
        pon(x, y, C["n"])
    return im


if __name__ == "__main__":
    grande = escena().resize((N * 22, N * 22), Image.NEAREST)
    grande.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "logo-pixel2-1024.png"))
    for nombre, lado in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180),
                         ("apple-touch-icon-precomposed.png", 180)):
        grande.resize((lado, lado), Image.LANCZOS).save(os.path.join(WEB, nombre))
    # Android puede recortar un círculo: la escena al 84 % sobre cielo y suelo
    maskable = Image.new("RGB", (512, 512), CIELO)
    maskable.paste(C["W"], (0, 440, 512, 512))
    maskable.paste(grande.resize((430, 430), Image.LANCZOS), (41, 41))
    maskable.save(os.path.join(WEB, "icon-maskable-512.png"))
    print("hecho")
