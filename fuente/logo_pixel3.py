"""Logo de Cimas en pixel art: un montañero cabezón con barba pelirroja y gorro de lana
salta por una escalera de bloques y agarra el mástil de la cima, con fuegos artificiales.
Rejilla de 48x48 ampliada sin suavizar."""
import os
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(os.path.dirname(OUT), "web")
N = 48

C = {
    # Montañero
    "F": (252, 252, 252), "B": (48, 104, 216), "b": (24, 56, 140),
    "S": (252, 196, 152), "E": (24, 24, 40), "R": (212, 100, 32), "r": (150, 60, 16),
    "Y": (252, 204, 40), "y": (204, 140, 16), "P": (128, 76, 32), "p": (84, 44, 12),
    "L": (64, 80, 72), "K": (92, 48, 20),
    # Escena
    "n": (252, 252, 252), "m": (196, 216, 252),
    "A": (160, 96, 0), "M": (252, 188, 40), "N": (252, 240, 160),
    "1": (252, 232, 80), "2": (252, 120, 200), "3": (120, 240, 252),
}
MONTANERO = [
    "....FF..........",
    "...BBBB.........",
    "..BBBBBB........",
    ".BbBbBbBb.......",
    ".bbbbbbbbb......",
    ".SSSSSSSSS......",
    ".SSESSSESS......",
    ".SSESSSESS....SS",
    ".RSSSSSSSR...YY.",
    ".RRRSSSRRR..YY..",
    ".RRRRrRRRR.YY...",
    "PPRRRRRRRYYY....",
    "PPYYRRRYYYY.....",
    "PPYYYYYYYY......",
    "PpYYYyYYYY......",
    ".pLLLL.LLL......",
    ".LLL....LLL.....",
    "KKK......KKK....",
]
NUBE = ["....nnnn....", "..nnnnnnnn..", ".nnnnnnnnnnn", "nnnnnnnnnnnn", ".mmmmmmmmmm."]
MONEDA = [".AAA.", "AMMMA", "AMNMA", "AMNMA", "AMMMA", ".AAA."]


def fuego(pon, cx, cy, color):
    """Fuego artificial: 8 rayos de puntos alrededor de un centro."""
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for paso in (2, 3, 4):
            if paso == 4 and dx and dy:
                continue
            pon(cx + dx * paso, cy + dy * paso, color)
    pon(cx, cy, C["n"])


def escena() -> Image.Image:
    im = Image.new("RGB", (N, N))
    px = im.load()
    for y in range(N):  # cielo un poco más oscuro arriba
        for x in range(N):
            px[x, y] = (72, 124, 236) if y < 12 else (92, 148, 252)

    def pon(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            px[x, y] = c

    def sprite(forma, x0, y0):
        for y, fila in enumerate(forma):
            for x, ch in enumerate(fila):
                if ch in C:
                    pon(x0 + x, y0 + y, C[ch])

    fuego(pon, 6, 6, C["1"])
    fuego(pon, 16, 3, C["2"])
    fuego(pon, 30, 8, C["3"])
    sprite(NUBE, 1, 15)

    # Montañas lejanas, azuladas, con nieve
    for cima_x, cima_y in ((10, 24), (24, 20)):
        for x in range(N):
            arriba = cima_y + abs(x - cima_x)
            for y in range(arriba, 40):
                nieve = y - cima_y < 3
                pon(x, y, (236, 244, 252) if nieve else (124, 132, 200) if x <= cima_x else (100, 104, 172))

    # Escalera de bloques hasta la cima (bloques de 4x4 con relieve)
    suelo = 40
    escalones = [(17, 1), (21, 2), (25, 3), (29, 4), (33, 5)] + [(x, 6) for x in range(37, 48, 4)]
    for x0, alto in escalones:
        for fila in range(alto):
            y0 = suelo - 4 * (fila + 1)
            for dy in range(4):
                for dx in range(4):
                    if dx == 0 or dy == 0:
                        c = (252, 188, 140)
                    elif dx == 3 or dy == 3:
                        c = (96, 40, 8)
                    else:
                        c = (200, 92, 32)
                    pon(x0 + dx, y0 + dy, c)
    # Nieve sobre la cima
    for x in range(37, N):
        pon(x, suelo - 24, (252, 252, 252))

    # Mástil con remate dorado y banderín rojo
    mastil = 42
    for y in range(3, suelo - 24):
        pon(mastil, y, (232, 232, 232))
    for x, y in ((mastil, 1), (mastil - 1, 2), (mastil, 2), (mastil + 1, 2)):
        pon(x, y, C["M"])
    for y, largo in enumerate([1, 2, 3, 4, 5, 4, 3, 2, 1]):  # ondea hacia la derecha
        for x in range(largo):
            pon(mastil + 1 + x, 3 + y, (232, 40, 32) if y != 4 else (252, 252, 252))

    # Suelo de ladrillos
    for y in range(suelo, N):
        for x in range(N):
            fila = y - suelo
            junta = fila % 4 == 3 or (x + (4 if fila // 4 % 2 else 0)) % 8 == 7
            pon(x, y, (96, 32, 0) if junta else (252, 156, 100) if fila % 4 == 0 else (200, 76, 12))

    # Monedas en arco y el montañero agarrando el mástil
    sprite(MONEDA, 6, 28)
    sprite(MONEDA, 12, 22)
    sprite(MONTANERO, 26, 0)
    for x, y in ((31, 22), (33, 21), (29, 23)):  # polvo del salto
        pon(x, y, C["n"])
    return im


if __name__ == "__main__":
    grande = escena().resize((N * 22, N * 22), Image.NEAREST)
    grande.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "logo-pixel3-1024.png"))
    for nombre, lado in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180),
                         ("apple-touch-icon-precomposed.png", 180)):
        grande.resize((lado, lado), Image.LANCZOS).save(os.path.join(WEB, nombre))
    # Android puede recortar un círculo: la escena al 84 % sobre cielo y suelo
    maskable = Image.new("RGB", (512, 512), (72, 124, 236))
    maskable.paste((92, 148, 252), (0, 128, 512, 440))
    maskable.paste((200, 76, 12), (0, 440, 512, 512))
    maskable.paste(grande.resize((430, 430), Image.LANCZOS), (41, 41))
    maskable.save(os.path.join(WEB, "icon-maskable-512.png"))
    print("hecho")
