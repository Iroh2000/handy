"""Фон «Дом»: уютная гостиная вечером, камин, большое окно с лунным лесом.

python -X utf8 home.py <файл.webp> [лучей на точку] [масштаб]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c                                                                          # noqa: E402
from voxel import World                                                                     # noqa: E402

w = World(5)
R, M = w.rng, w.mat
M("floor", "#b98a5e", floor=True)
M("wall", "#4a7f86"); M("panel", "#7a4b2b", rough=0.5); M("beam", "#5a3620"); M("ceil", "#8a5c38"); M("white", "#e8e2d4", rough=0.5); M("paper", "#ece4d0")
M("wood", "#b07a45", rough=0.45); M("dwood", "#6b4426", rough=0.5); M("black", "#17141a", rough=0.4); M("dsteel", "#3a3f50", rough=0.35, metal=0.5); M("brass", "#d8a040", rough=0.25, metal=0.8)
M("brick", "#a8503a"); M("brick2", "#8a3c2c"); M("brick3", "#bb6a4c"); M("soot", "#1c1512"); M("red", "#b8322a"); M("orange", "#ee7a1c"); M("yellow", "#efb03a")
M("sofa", "#c9683c"); M("sofa2", "#963f24"); M("cush", "#e8b04a"); M("cush2", "#2f7f86"); M("knit", "#e6dcc6"); M("rug", "#8a2f35"); M("rug2", "#e2b566"); M("rug3", "#274d63")
M("pot", "#c8643c"); M("soil", "#3a281c"); M("leaf", "#2f6b33"); M("leaf2", "#4d9a45"); M("leaf3", "#8bbf4d")
M("pine", "#1d3d48"); M("pine2", "#284f58"); M("snow", "#b9cdf0"); M("hill", "#4b5f9a"); M("trunk", "#2a2230"); M("vest", "#c4e02c"); M("stripe", "#dfe4ea")
for i, k in enumerate(("#c8452f", "#2f6fb8", "#e0a02c", "#3f9468", "#d8d2c4")):
    M(f"bk{i + 1}", k)
M("moon", "#fff3d0", 5.0); M("w_warm", "#ffb45e", 1.6); M("ember", "#ff4a10", 3.0); M("star", "#ffd36a", 3.0)
M("l_fire", "#ff7a1e", 34, lamp=True); M("l_fire2", "#ffb03a", 48, lamp=True); M("l_lamp", "#ffb765", 26, lamp=True); M("l_string", "#ffab4a", 60, lamp=True)
M("l_candle", "#ffb040", 60, lamp=True); M("l_fill", "#ffc9a0", 30, lamp=True); M("l_cool", "#8fa6ff", 34, lamp=True); M("l_moonl", "#8fb0ff", 10, lamp=True)

X, TOP, BACK = 90, 112, 312

# ---------- за окном: лунный лес ----------
for x in range(-256, 256):                                              # холмы
    for z0, base, amp, m in ((380, 16, 7, "snow"), (470, 38, 14, "snow"), (600, 64, 26, "hill")):
        h = base + amp * (np.sin(x / 41 + z0) + 0.5 * np.sin(x / 17 + z0 * 2))
        w.box(x, x + 1, 0, max(2, h), z0, z0 + 24, m)


def pine(x, z, y, h):
    w.box(x - 1, x + 1, y, y + h * 0.3, z, z + 2, "trunk")
    n = int(h * 0.85)
    for i in range(n):
        k = i / n
        r = (h * 0.24) * (1 - k) * (0.65 + 0.35 * (1 - (i % 7) / 7))
        w.cyl(x, y + h * 0.18 + i, z, r, 1, "snow" if i % 7 == 6 or (i % 7 == 5 and R.random() < 0.5) else ("pine" if i % 3 else "pine2"))


for x, z, y, h in ((-66, 440, 18, 62), (-38, 400, 10, 74), (-14, 455, 22, 50), (36, 430, 18, 58), (62, 398, 12, 80), (88, 450, 20, 60), (14, 520, 34, 46), (-90, 520, 34, 54), (-52, 540, 40, 50), (50, 530, 36, 52)):
    pine(x, z, y, h)
w.ball(44, 122, 640, 13, "moon")
hx, hz = -4, 474                                                        # домик вдали
w.box(hx, hx + 16, 36, 48, hz - 10, hz, "dwood")
for i in range(9):
    w.box(hx - 2 + i, hx + 18 - i, 48 + i, 49 + i, hz - 12, hz + 1, "snow")
w.box(hx + 3, hx + 6, 40, 44, hz - 11, hz - 10, "w_warm"); w.box(hx + 10, hx + 13, 40, 44, hz - 11, hz - 10, "w_warm")

# ---------- комната ----------
w.box(-X - 4, X + 4, 0, 1, 0, BACK + 4, "floor")
for x in (-X - 4, X):
    w.box(x, x + 4, 1, TOP, 0, BACK, "wall")
w.box(-X, X, 1, TOP, BACK, BACK + 4, "wall")
w.box(-X - 4, X + 4, TOP, TOP + 4, 20, BACK + 6, "ceil")
for z in range(30, BACK, 6):
    w.box(-X, X, TOP - 1, TOP, z, z + 1, "beam")
for x in (-60, 0, 58):
    w.box(x - 4, x + 5, TOP - 9, TOP, 20, BACK, "beam")
for z in (110, 214):
    w.box(-X, X, TOP - 13, TOP - 5, z, z + 8, "beam")
for x in range(-X, X, 6):                                               # деревянная панель понизу
    w.box(x, x + 5, 1, 30, BACK - 1, BACK, "panel")
w.box(-X, X, 30, 32, BACK - 2, BACK, "dwood"); w.box(-X, X, 1, 4, BACK - 2, BACK, "dwood")
for s in (-X, X - 1):
    for z in range(20, BACK, 6):
        w.box(s, s + 1, 1, 30, z, z + 5, "panel")
    w.box(s - 1, s + 2, 30, 32, 20, BACK, "dwood")

# ---------- окно ----------
wx0, wx1, wy0, wy1 = -24, 40, 30, 88
w.box(wx0 - 3, wx1 + 3, wy0 - 3, wy1 + 3, BACK - 3, BACK + 4, "white")
w.box(wx0, wx1, wy0, wy1, BACK - 3, BACK + 5, None)
for x in (wx0 + 20, wx0 + 42):
    w.box(x, x + 2, wy0, wy1, BACK - 1, BACK + 2, "white")
w.box(wx0, wx1, wy0 + 38, wy0 + 40, BACK - 1, BACK + 2, "white")
w.box(wx0 - 5, wx1 + 5, wy0 - 5, wy0 - 2, BACK - 12, BACK, "wood")
for x0, x1 in ((wx0 - 13, wx0 - 1), (wx1 + 1, wx1 + 13)):                # шторы
    for x in range(x0, x1):
        d = 3 if (x - x0) % 4 < 2 else 5
        w.box(x, x + 1, 5, wy1 + 7, BACK - 3 - d, BACK - 2, "cush")
w.box(wx0 - 16, wx1 + 16, wy1 + 7, wy1 + 9, BACK - 8, BACK - 6, "brass")
c.garland(w, (wx0 - 12, wy1 + 6, BACK - 10), (wx1 + 12, wy1 + 6, BACK - 10), 9, 12, "l_string", "dwood")
c.plant(w, wx0 + 6, BACK - 8, y=28, r=5, tall=8); c.plant(w, wx1 - 6, BACK - 8, y=28, r=4, tall=6)
w.cyl(6, 28, BACK - 8, 2, 5, "white"); w.light(5, 7, 33, 35, BACK - 9, BACK - 7, "l_candle")
w.cyl(12, 28, BACK - 8, 1.6, 3, "white"); w.light(12, 13, 31, 33, BACK - 9, BACK - 8, "l_candle")

# ---------- камин слева ----------
fx0, fx1, fz = -84, -34, 278


def bricks(x0, x1, y0, y1, z0, z1):
    for y in range(y0, y1):
        for x in range(x0, x1):
            row = (y - y0) // 3
            if (y - y0) % 3 == 2 or (x + row % 2 * 3) % 6 == 5:
                m = "soot" if R.random() < 0.15 else "brick2"
            else:
                m = ["brick", "brick3", "brick", "brick2"][((x + row % 2 * 3) // 6 * 7 + row * 5) % 4]
            w.box(x, x + 1, y, y + 1, z0, z1, m)


bricks(fx0, fx1, 1, 48, fz, BACK); bricks(fx0 + 9, fx1 - 9, 52, TOP - 1, fz + 10, BACK)
w.box(fx0 - 3, fx1 + 3, 48, 52, fz - 5, BACK, "wood"); w.box(fx0 - 2, fx1 + 2, 46, 48, fz - 3, BACK, "dwood")
w.box(fx0 + 10, fx1 - 10, 4, 34, fz - 1, fz + 24, None); w.box(fx0 + 10, fx1 - 10, 3, 34, fz + 23, fz + 25, "soot")
for i in range(fx1 - fx0 - 20):                                         # свод
    d = abs(i - 14.5) / 15
    w.box(fx0 + 10 + i, fx0 + 11 + i, 34 - int(7 * d ** 3), 35, fz, fz + 24, "brick2")
w.box(fx0 - 3, fx1 + 3, 1, 4, fz - 12, fz + 24, "brick3")
mid = (fx0 + fx1) // 2
for a, b, y in ((-11, 10, 5), (-9, 12, 8)):                              # поленья и огонь
    w.cyl(mid + a, y, fz + 9 + y % 3, 2, b - a, "beam", "x")
w.line((mid - 8, 5, fz + 5), (mid + 7, 12, fz + 12), "beam", 3)
for i in range(-10, 11, 2):
    w.dot(mid + i, 5 + abs(i) % 3, fz + 6, "ember")
for dx, h in ((-9, 5), (-7, 9), (-5, 7), (-3, 15), (-1, 19), (1, 14), (3, 17), (5, 9), (7, 11), (9, 4)):      # языки пламени
    z = fz + 9 + abs(dx) % 3
    w.light(mid + dx - 1, mid + dx + 1, 10, 10 + round(h * 0.55), z, z + 2, "l_fire2"); w.light(mid + dx, mid + dx + 1, 10 + round(h * 0.55), 10 + h, z, z + 1, "l_fire")
for x in range(fx0 + 10, fx1 - 9, 4):                                   # решётка
    w.box(x, x + 1, 4, 11, fz - 2, fz - 1, "black")
w.box(fx0 + 10, fx1 - 9, 10, 11, fz - 2, fz - 1, "black")
for x, h in ((fx0 + 3, 7), (fx0 + 7, 5), (fx1 - 5, 8)):                  # свечи на полке
    w.cyl(x, 52, fz + 1, 1.5, h, "white"); w.light(x, x + 1, 52 + h, 54 + h, fz + 1, fz + 2, "l_candle")
c.books(w, fx0 + 14, fx0 + 24, 52, fz, 8, 6)
c.frame(w, mid - 13, 60, fz + 8, 26, 24, lambda i, j: "rug3" if (i - .5) ** 2 + (j - .52) ** 2 > .2 else ("paper"), "brass")
w.picture(mid - 13, 60, fz + 6, 26, 24, "orange", c.helmet_face(26, 24))
w.box(fx1 + 5, fx1 + 7, 1, 20, fz + 2, fz + 4, "black"); w.box(fx1 + 3, fx1 + 9, 1, 2, fz, fz + 6, "black")                    # кочерга
for i in range(3):
    for j in range(3 - i):
        w.cyl(fx0 + 5 + j * 5 + i * 2.5, 6 + i * 4, fz - 11, 2, 9, "wood" if (i + j) % 2 else "beam", "z")

# ---------- стеллаж справа у стены ----------
sx0, sx1 = 58, 88
w.box(sx0, sx1, 1, 92, BACK - 12, BACK - 1, "dwood")
for k, y in enumerate(range(4, 88, 14)):
    w.box(sx0 + 2, sx1 - 2, y, y + 12, BACK - 13, BACK - 3, None)
    if k in (1, 4):
        c.books(w, sx0 + 2, sx1 - 14, y, BACK - 10, 10, 6); w.cyl(sx1 - 8, y, BACK - 8, 2.4, 6, ["pot", "white"][k % 2], r2=1.4)
    elif k == 2:
        c.plant(w, sx0 + 8, BACK - 8, y=y, r=4, tall=5); c.books(w, sx0 + 15, sx1 - 3, y, BACK - 10, 9, 6)
    elif k == 3:                                                        # каска на полке
        w.ball(sx0 + 14, y + 1, BACK - 9, 5, "white"); w.box(sx0 + 6, sx0 + 23, y, y + 1, BACK - 13, BACK - 3, "white")
    else:
        c.books(w, sx0 + 2, sx1 - 2, y, BACK - 10, 11, 6)
w.ball(sx0 + 8, 97, BACK - 7, 5, "rug3"); w.ball(sx0 + 8, 97, BACK - 7, 5, "leaf2", 0.35)                                      # глобус
c.plant(w, sx1 - 8, BACK - 7, y=92, r=6, tall=8)

# ---------- диван, торшер, столик ----------
qx0, qx1, qz = 24, 86, 236
w.box(qx0, qx1, 3, 13, qz, qz + 26, "sofa2"); w.box(qx0, qx1, 12, 34, qz + 20, qz + 30, "sofa")
for x in range(qx0 + 7, qx1 - 8, 24):
    w.box(x, x + 23, 13, 18, qz - 1, qz + 20, "sofa"); w.box(x + 1, x + 22, 18, 33, qz + 17, qz + 21, "sofa")
for x in (qx0, qx1 - 7):
    w.box(x, x + 7, 3, 24, qz - 2, qz + 26, "sofa"); w.box(x + 1, x + 6, 24, 25, qz - 1, qz + 25, "sofa")
for x in (qx0 + 1, qx1 - 4):
    w.box(x, x + 3, 1, 3, qz, qz + 3, "dwood")
w.box(qx0 + 9, qx0 + 20, 18, 29, qz + 12, qz + 16, "cush"); w.box(qx1 - 24, qx1 - 13, 18, 29, qz + 12, qz + 16, "cush2"); w.box(qx1 - 21, qx1 - 16, 21, 26, qz + 11, qz + 12, "knit")
for z in range(qz - 3, qz + 31):                                        # плед на подлокотнике
    w.box(qx0 - 1, qx0 + 8, 25, 26, z, z + 1, "knit" if z % 4 < 2 else "red") if z < qz + 25 else None
for y in range(9, 26):
    w.box(qx0 - 1, qx0 + 8, y, y + 1, qz - 4, qz - 3, "knit" if y % 4 < 2 else "red")
lx, lz = 14, 268                                                        # торшер
w.cyl(lx, 1, lz, 5, 2, "black"); w.box(lx, lx + 1, 3, 54, lz, lz + 1, "brass")
w.light(lx - 3, lx + 4, 54, 62, lz - 3, lz + 4, "l_lamp")
for i in range(13):                                                     # абажур: видно светящуюся середину снизу
    r = 9 - i * 0.28
    for a in np.linspace(0, 2 * np.pi, 80):
        if i > 6 or np.sin(a) > -0.2:
            w.dot(lx + r * np.cos(a), 52 + i, lz + r * np.sin(a), "knit")
tx, tz = -2, 226                                                        # столик
w.cyl(tx, 10, tz, 13, 2, "wood")
for dx, dz in ((-8, -6), (8, -6), (-8, 6), (8, 6)):
    w.box(tx + dx, tx + dx + 2, 1, 10, tz + dz, tz + dz + 2, "dwood")
w.cyl(tx - 4, 12, tz - 2, 2, 4, "red"); w.box(tx + 2, tx + 10, 12, 14, tz - 4, tz + 2, "bk2"); w.box(tx + 3, tx + 9, 14, 15, tz - 4, tz + 1, "paper")
w.cyl(tx + 1, 12, tz + 6, 1.6, 4, "white"); w.light(tx + 1, tx + 2, 16, 18, tz + 6, tz + 7, "l_candle")

# ---------- вешалка у правой стены: жилет и каска ----------
w.box(X - 2, X, 58, 62, 176, 226, "wood")
for z in (184, 200, 216):
    w.box(X - 6, X - 2, 58, 60, z, z + 2, "brass")
for y in range(34, 59):
    w.box(X - 6, X - 3, y, y + 1, 178, 192, "stripe" if y in (40, 41, 42, 48, 49) else "vest")
w.ball(X - 6, 60, 201, 6, "white", sy=0.8); w.box(X - 13, X - 2, 58, 60, 193, 210, "white")
w.box(X - 5, X - 3, 30, 58, 212, 222, "cush2")

# ---------- ковёр ----------
for x in range(-50, 51):
    for z in range(140, 212):
        r = ((x / 50) ** 2 + ((z - 176) / 36) ** 2) ** 0.5
        if r < 1:
            a = np.arctan2((z - 176) / 36, x / 50)
            star = 0.62 + 0.10 * np.cos(8 * a)
            w.dot(x, 0, z, "rug2" if r > 0.94 or abs(r - 0.80) < 0.025 or abs(r - star) < 0.03 or r < 0.10 else ("rug3" if r > 0.80 or 0.18 < r < 0.30 else "rug"))

# ---------- передний план у краёв ----------
c.palm(w, 58, 132, h=42)
w.box(-70, -46, 1, 3, 120, 140, "dwood")                                # корзина с дровами и фонарь
for i in range(3):
    for j in range(4 - i):
        w.cyl(-68 + j * 6 + i * 3, 5 + i * 5, 121, 2.6, 18, ["wood", "beam", "dwood"][(i + j) % 3], "z")
        w.cyl(-68 + j * 6 + i * 3, 5 + i * 5, 120, 2.0, 1, "cush", "z")
gx, gz = -42, 124
w.box(gx - 3, gx + 4, 1, 2, gz - 3, gz + 4, "black"); w.box(gx - 3, gx + 4, 9, 10, gz - 3, gz + 4, "black"); w.box(gx, gx + 1, 10, 13, gz, gz + 1, "black")
for dx in (-3, 3):
    for dz in (-3, 3):
        w.box(gx + dx, gx + dx + 1, 1, 10, gz + dz, gz + dz + 1, "black")
w.cyl(gx, 2, gz, 1.5, 3, "white"); w.light(gx, gx + 1, 5, 8, gz, gz + 1, "l_candle")
w.box(40, 48, 1, 4, 108, 122, "red"); w.box(41, 47, 4, 5, 109, 121, "paper"); w.box(40, 48, 5, 6, 108, 122, "red")               # книга на полу
c.garland(w, (-86, 98, 200), (86, 98, 200), 8, 13, "l_string", "dwood")
# мягкий свет из-за камеры, в кадр не попадает
w.light(-60, -20, 88, 104, 0, 2, "l_fill"); w.light(20, 60, 88, 104, 0, 2, "l_cool")

if __name__ == "__main__":
    out = sys.argv[1]
    spp = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    w.render(out, dict(skyTop="#0a1450", skyMid="#2a4aa8", skyLow="#7fa0e8", sky=0.7, haze="#4a68c0", hazeK=0.0022, hazeFrom=350.0, stars=1.0),
             floor_kind=2, spp=spp, scale=scale, exposure=1.5)
