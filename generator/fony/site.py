"""Фон «Стройка»: ночной неоновый город, каркас дома с краном, бытовка прораба, жилой дом, офисная башня.

python site.py <файл.webp> [лучей на точку] [масштаб]
"""
import sys
from functools import partial

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import common                                                                               # noqa: E402
from common import crane_icon, helmet_face                                                  # noqa: E402
from voxel import World                                                                     # noqa: E402

w = World(7)
R = w.rng
M = w.mat
tower, roof, board = (partial(f, w) for f in (common.tower, common.roof, common.board))
M("floor", "#918da0", floor=True)
M("concrete", "#8b8996"); M("concrete2", "#6d6b7a"); M("dark", "#23222e", rough=0.5); M("black", "#121119", rough=0.4)
M("steel", "#8e95a6", rough=0.3, metal=0.7); M("dsteel", "#454b5c", rough=0.35, metal=0.5); M("rust", "#8a4a2c")
M("yellow", "#f0a818", rough=0.45); M("orange", "#ee5a14", rough=0.5); M("white", "#dfe2ea", rough=0.5); M("red", "#c02a22", rough=0.5)
M("blue", "#2360a8", rough=0.45); M("dblue", "#18406f", rough=0.45); M("wood", "#a8713c"); M("dwood", "#6b4426"); M("brick", "#a4492f"); M("brick2", "#863824")
M("net", "#1f8f6a"); M("leaf", "#2f6b33"); M("leaf2", "#4d8a38"); M("leaf3", "#7b4a8a"); M("cream", "#d8c6a4"); M("roof", "#6a2f3a"); M("sack", "#b7ab95")
common.city_mats(w)
# лампы, которые освещают сцену
M("l_flood", "#ffe3b8", 210, lamp=True); M("l_bulb", "#ffb765", 60, lamp=True); M("l_win", "#ff9a34", 8.5, lamp=True); M("l_house", "#ff8f2e", 8, lamp=True)
M("l_pink", "#ff2fae", 17, lamp=True); M("l_cyan", "#18d8ff", 14, lamp=True); M("l_amber", "#ff7a10", 40, lamp=True); M("l_vio", "#8b3dff", 15, lamp=True)
M("l_string", "#ffab4a", 75, lamp=True); M("l_lamp", "#ff9433", 34, lamp=True)
M("l_moon", "#8f8cff", 22, lamp=True); M("l_key", "#ffb27a", 20, lamp=True)

w.box(-256, 256, 0, 1, 0, 336, "floor")


# ---------- город ----------
for x in range(-250, 250, 24):                                        # дальний ряд
    h = int(R.integers(70, 175))
    tower(x, x + int(R.integers(17, 26)), 650 + int(R.integers(0, 14)), h, R.choice(["t1", "t2", "t3"]), p=0.5, mix=(1, 1, 3, 4, 4, 1), cw=1, ch=2, gx=2, gy=2, depth=30)
    if R.random() < 0.5:
        roof(x, x + 18, 650, h, 14)
for x0, x1, z, h, wall in ((-222, -186, 560, 205, "t1"), (-176, -146, 590, 150, "t3"), (-138, -98, 545, 236, "t2"), (-88, -60, 585, 176, "t1"),
                           (-50, -14, 560, 214, "t3"), (-4, 26, 595, 160, "t1"), (34, 66, 565, 196, "t2"), (150, 186, 560, 222, "t3"), (194, 236, 590, 170, "t1")):
    tower(x0, x1, z, h, wall)
    tower(x0 + 6, x1 - 6, z + 4, h + 24, wall, depth=28)
    roof(x0 + 6, x1 - 6, z + 4, h + 24)

# неоновые полосы и вывески
for x, z, y0, y1, m in ((-100, 544, 60, 200, "n_cyan"), (-137, 544, 90, 226, "n_pink"), (-16, 559, 90, 205, "n_vio"), (34, 564, 70, 186, "n_cyan"),
                        (-221, 559, 70, 195, "n_vio"), (184, 559, 80, 210, "n_pink"), (-62, 584, 60, 170, "n_blue" if "n_blue" in w.ids else "n_cyan")):
    w.box(x, x + 1, y0, y1, z - 1, z, m)


def chevrons(bw, bh):
    def f(d, k):
        for i in range(3):
            y = (.2 + .24 * i) * bh * k
            d.line((bw * k * .25, y + bh * k * .13, bw * k * .5, y, bw * k * .75, y + bh * k * .13), fill=255, width=int(k * 1.6))
    return f


board(-84, 128, 540, 26, 30, "n_pink", "n_pink", chevrons(26, 30))
board(158, 150, 556, 22, 34, "n_vio", "n_pink", crane_icon(22, 34))
board(-214, 120, 556, 24, 30, "n_cyan", "n_cyan", crane_icon(24, 30))
board(40, 118, 562, 22, 22, "n_cyan", "n_pink", helmet_face(22, 22))

# ---------- офисная башня: ряды светлых этажей, видны столы и люди ----------
ox0, ox1, oz, oh = 76, 142, 430, 176
w.box(ox0, ox1, 0, oh, oz, oz + 50, "t2")
for y in range(6, oh - 8, 11):
    lit = R.random() < 0.72
    tone = R.choice(["w_white", "w_warm", "w_cyan"], p=[0.45, 0.4, 0.15])
    for x in range(ox0 + 2, ox1 - 5, 6):
        on = lit and R.random() < 0.8
        w.box(x, x + 5, y, y + 8, oz, oz + 1, tone if on else "glassd")
        if on:                                                                              # столы и люди на фоне света
            w.box(x, x + 5, y, y + 2, oz - 1, oz, "dark") if R.random() < 0.5 else None
            if R.random() < 0.25:
                w.box(x + 1, x + 3, y, y + 5, oz - 1, oz, "black")
    for z in range(oz + 2, oz + 46, 6):
        w.box(ox0, ox0 + 1, y, y + 8, z, z + 5, tone if lit and R.random() < 0.7 else "glassd")
w.box(ox0 - 1, ox0, 6, oh, oz - 1, oz, "n_cyan"); w.box(ox1, ox1 + 1, 6, oh, oz - 1, oz, "n_cyan")
w.box(ox0 - 2, ox1 + 2, oh, oh + 3, oz - 2, oz + 52, "t3"); w.box(ox0 - 1, ox1 + 1, oh + 3, oh + 4, oz - 2, oz - 1, "n_cyan")
roof(ox0, ox1, oz, oh + 3, 30)
w.box(ox0 + 14, ox1 - 14, oh + 3, oh + 18, oz + 10, oz + 40, "t1")

# ---------- строящийся дом ----------
bx0, bx1, bz0, bz1, FH = -118, 26, 352, 412, 23
floors = 5
for f in range(floors + 1):
    y = f * FH
    w.box(bx0, bx1, y, y + 3, bz0, bz1, "concrete")
    if f == floors:
        break
    for x in range(bx0, bx1, 28):
        for z in (bz0 + 2, bz0 + 28, bz1 - 6):
            w.box(x + 1, x + 6, y + 3, y + FH, z, z + 4, "concrete2")
    w.box(bx1 - 6, bx1 - 1, y + 3, y + FH, bz0 + 2, bz0 + 6, "concrete2")
    w.box(bx0, bx1, y + 3, y + FH, bz1 - 2, bz1, "concrete2" if f < 5 else None)
    for i, x in enumerate(range(bx0 + 6, bx1 - 20, 28)):
        q = R.random()
        if f < 3 and q < 0.6:                                                               # кирпичная стена с окном
            for yy in range(y + 3, y + FH):
                for xx in range(x, x + 23):
                    w.dot(xx, yy, bz0 + 4, "brick" if ((xx + 3 * (yy // 2 % 2)) // 3 + yy // 2) % 3 else "brick2")
            w.box(x + 6, x + 17, y + 8, y + 19, bz0 + 4, bz0 + 5, "w_warm" if q < 0.22 else "glassd")
            w.box(x + 11, x + 12, y + 8, y + 19, bz0 + 3, bz0 + 4, "white")
        elif q < 0.85:                                                                      # опалубка: стойки
            for xx in range(x + 2, x + 22, 7):
                w.box(xx, xx + 1, y + 3, y + FH, bz0 + 12, bz0 + 13, "orange")
    for x in (bx0 + 20, bx0 + 76, bx0 + 118):                                                # рабочие лампы под плитой
        if (f + x // 10) % 3 != 0:
            w.box(x, x + 1, y + FH - 4, y + FH, bz0 + 14, bz0 + 15, "black")
            w.light(x - 1, x + 2, y + FH - 6, y + FH - 4, bz0 + 13, bz0 + 16, "l_bulb")
top = floors * FH + 3
for x in range(bx0, bx1, 28):                                                               # выпуски арматуры
    for dx in (1, 3, 5):
        for z in (bz0 + 2, bz0 + 5):
            w.box(x + dx, x + dx + 1, top, top + int(R.integers(9, 14)), z, z + 1, "rust")
w.box(bx0 + 30, bx0 + 60, top, top + 13, bz0 + 6, bz0 + 8, "wood")                          # щиты опалубки
for x in range(bx0 + 30, bx0 + 60, 6):
    w.box(x, x + 1, top, top + 15, bz0 + 5, bz0 + 6, "dwood")
for x in range(bx0, bx1, 7):                                                                # ограждение наверху
    w.box(x, x + 1, top, top + 6, bz0, bz0 + 1, "yellow")
w.box(bx0, bx1, top + 5, top + 6, bz0, bz0 + 1, "yellow")
# леса
sx0, sx1, sh = bx0 - 2, bx0 + 86, floors * FH - 18
for x in range(sx0, sx1 + 1, 11):
    for z in (bz0 - 9, bz0 - 2):
        w.box(x, x + 1, 0, sh, z, z + 1, "steel")
for y in range(11, sh, 11):
    w.box(sx0, sx1, y, y + 1, bz0 - 9, bz0 - 1, "wood")
    w.box(sx0, sx1, y + 5, y + 6, bz0 - 9, bz0 - 8, "steel")
    k = (y // 11) % 4 * 22
    w.line((sx0 + k, y, bz0 - 10), (sx0 + k + 11, y + 11, bz0 - 10), "steel")
for y0 in range(0, sh - 12, 11):                                                            # лестницы
    x = sx0 + 60 + (y0 // 11 % 2) * 6
    w.line((x, y0, bz0 - 6), (x + 7, y0 + 11, bz0 - 6), "yellow")
for y in range(44, 90):                                                                    # сетка на части лесов
    for x in range(sx0 + 1, sx0 + 34):
        if (x + y) % 2 == 0 and y < 88 - 4 * np.sin(x / 5):
            w.dot(x, y, bz0 - 10, "net")

# ---------- башенный кран ----------
kx, kz, kh = 44, 372, 146
for y in range(0, kh):
    for dx, dz in ((0, 0), (8, 0), (0, 8), (8, 8)):
        w.box(kx + dx, kx + dx + 2, y, y + 1, kz + dz, kz + dz + 2, "yellow")
for y in range(0, kh, 10):
    w.box(kx, kx + 10, y, y + 1, kz, kz + 10, "yellow"); w.box(kx + 2, kx + 8, y, y + 1, kz + 2, kz + 8, None)
    a, b = (0, 8) if y // 10 % 2 else (8, 0)
    w.line((kx + a, y, kz), (kx + b, y + 10, kz), "yellow"); w.line((kx, y, kz + a), (kx, y + 10, kz + b), "yellow")
w.box(kx - 2, kx + 12, kh, kh + 4, kz - 2, kz + 12, "dsteel")
w.box(kx - 9, kx, kh + 4, kh + 15, kz - 4, kz + 5, "white"); w.box(kx - 10, kx - 9, kh + 7, kh + 13, kz - 3, kz + 4, "w_cyan")
w.box(kx - 8, kx - 1, kh + 7, kh + 13, kz - 5, kz - 4, "w_cyan")
jy, j0, j1 = kh + 16, -138, 104
for x in range(j0, j1):                                                                     # стрела
    w.box(x, x + 1, jy, jy + 1, kz + 1, kz + 2, "yellow"); w.box(x, x + 1, jy, jy + 1, kz + 8, kz + 9, "yellow")
    if x < 60:
        w.box(x, x + 1, jy + 8, jy + 9, kz + 4, kz + 6, "yellow")
for x in range(j0, 56, 8):
    w.line((x, jy, kz + 1), (x + 4, jy + 8, kz + 4), "yellow"); w.line((x + 4, jy + 8, kz + 4), (x + 8, jy, kz + 1), "yellow")
w.line((kx + 5, kh + 14, kz + 5), (kx + 5, kh + 42, kz + 5), "yellow", 2)
w.line((kx + 5, kh + 42, kz + 5), (j0 + 40, jy + 9, kz + 5), "dsteel"); w.line((kx + 5, kh + 42, kz + 5), (j1 - 6, jy + 1, kz + 5), "dsteel")
w.box(j1 - 18, j1 - 2, jy - 12, jy + 2, kz, kz + 10, "concrete2")
for x in range(j0 + 4, j1, 26):
    w.box(x, x + 2, jy - 1, jy, kz + 4, kz + 6, "w_warm")
w.box(kx + 5, kx + 7, kh + 43, kh + 45, kz + 5, kz + 7, "n_red"); w.box(j0, j0 + 2, jy + 2, jy + 4, kz + 4, kz + 6, "n_red"); w.box(j1, j1 + 2, jy + 1, jy + 3, kz + 4, kz + 6, "n_red")
hx = -30                                                                                    # крюк с балкой
w.box(hx - 3, hx + 4, jy - 3, jy, kz + 2, kz + 8, "dsteel")
w.box(hx - 1, hx, top + 26, jy - 3, kz + 4, kz + 5, "black"); w.box(hx + 1, hx + 2, top + 26, jy - 3, kz + 4, kz + 5, "black")
w.box(hx - 1, hx + 2, top + 22, top + 26, kz + 3, kz + 6, "yellow")
w.line((hx, top + 22, kz + 4), (hx - 14, top + 15, kz + 4), "black"); w.line((hx, top + 22, kz + 4), (hx + 14, top + 15, kz + 4), "black")
w.box(hx - 20, hx + 21, top + 14, top + 15, kz + 2, kz + 7, "red"); w.box(hx - 20, hx + 21, top + 10, top + 14, kz + 4, kz + 5, "red"); w.box(hx - 20, hx + 21, top + 9, top + 10, kz + 2, kz + 7, "red")

# ---------- забор и бордюр по краю площадки ----------
w.box(-256, 256, 1, 4, 322, 336, "concrete2")
for x in range(-150, 150, 24):
    if -8 <= x < 16:                                                                        # ворота открыты
        continue
    w.box(x, x + 1, 4, 24, 326, 327, "steel"); w.box(x + 22, x + 23, 4, 24, 326, 327, "steel")
    for y in (6, 22):
        w.box(x, x + 23, y, y + 1, 326, 327, "steel")
    for i in range(1, 22):
        for j in range(7, 22):
            if (i + j) % 4 == 0 or (i - j) % 4 == 0:
                w.dot(x + i, j, 326, "dsteel")
for x in range(-146, 150, 48):
    w.light(x, x + 3, 24, 27, 325, 328, "l_amber")

# ---------- бытовка прораба (слева) ----------
cx0, cx1, cz0, cz1 = -112, -46, 214, 246
CX0, w.shift = w.shift, 14
for x in range(cx0 + 4, cx1, 20):
    w.box(x, x + 6, 1, 4, cz0 + 2, cz1 - 2, "concrete")
w.box(cx0, cx1, 4, 34, cz0, cz1, "blue")
for x in range(cx0, cx1, 3):                                                                # рёбра профлиста
    w.box(x, x + 1, 6, 32, cz0, cz0 + 1, "dblue")
for z in range(cz0, cz1, 3):
    w.box(cx1 - 1, cx1, 6, 32, z, z + 1, "dblue")
for x in (cx0, cx1 - 3):
    w.box(x, x + 3, 4, 34, cz0 - 1, cz0 + 2, "dblue")
w.box(cx0 - 1, cx1 + 1, 34, 36, cz0 - 2, cz1 + 1, "dsteel")
w.box(cx0 - 1, cx1 + 1, 4, 6, cz0 - 1, cz1 + 1, "dsteel")
w.box(-91, -71, 13, 27, cz0 - 1, cz0 + 1, "white"); w.light(-90, -72, 14, 26, cz0 - 1, cz0, "l_win")
w.box(-82, -81, 14, 26, cz0 - 2, cz0 - 1, "white"); w.box(-90, -72, 20, 21, cz0 - 2, cz0 - 1, "white")
w.box(-88, -84, 14, 18, cz0 - 2, cz0 - 1, "dark"); w.box(-87, -85, 18, 20, cz0 - 2, cz0 - 1, "dark")
w.box(-92, -70, 11, 13, cz0 - 4, cz0, "dwood")
for x in range(-91, -71, 2):
    w.ball(x, 14, cz0 - 3, 1, "leaf2" if x % 4 else "leaf3", 0.7)
w.box(-64, -52, 5, 28, cz0 - 1, cz0, "white"); w.box(-62, -54, 7, 26, cz0 - 2, cz0 - 1, "dblue"); w.box(-61, -55, 17, 24, cz0 - 3, cz0 - 2, "w_warm")
w.box(-55, -54, 14, 15, cz0 - 3, cz0 - 2, "steel")
for i in range(3):                                                                          # крыльцо
    w.box(-66, -50, 1, 5 - i * 1.4, cz0 - 5 - i * 4, cz0 - 1 - i * 4, "wood")
w.light(-60, -56, 30, 32, cz0 - 4, cz0 - 1, "l_bulb")
w.box(-104, -96, 36, 42, cz0 + 8, cz0 + 18, "white"); w.cyl(-100, 39, cz0 + 7, 2, 1, "dark", "z")            # кондиционер
# знак Handy на крыше
SW, SH = 34, 28
w.box(-86, -85, 36, 44, cz0 + 4, cz0 + 5, "dsteel"); w.box(-58, -57, 36, 44, cz0 + 4, cz0 + 5, "dsteel")
w.box(-90, -90 + SW + 2, 41, 41 + SH + 2, cz0 + 3, cz0 + 5, "black")
w.picture(-89, 42, cz0 + 2, SW, SH, "n_pink", lambda d, k: d.rounded_rectangle((k * .2, k * .2, SW * k - k * .4, SH * k - k * .4), 3 * k, outline=255, width=int(k * 1.4)))
w.picture(-89, 42, cz0 + 2, SW, SH, "n_cyan", helmet_face(SW, SH))
w.light(-90, -90 + SW + 2, 40, 41, cz0 + 2, cz0 + 4, "l_pink")

w.shift = CX0

# ---------- жилой дом (справа) ----------
hx0, hx1, hz0, hz1 = 50, 118, 236, 286
w.box(hx0 - 2, hx1 + 2, 1, 4, hz0 - 2, hz1, "concrete")
w.box(hx0, hx1, 4, 42, hz0, hz1, "cream")
for y in range(5, 42, 4):
    w.box(hx0, hx1, y, y + 1, hz0, hz0 + 1, "sack"); w.box(hx0, hx0 + 1, y, y + 1, hz0, hz1, "sack")
for x in (hx0 - 1, hx1 - 2):
    w.box(x, x + 3, 4, 42, hz0 - 1, hz0 + 2, "white")
mid = (hx0 + hx1) // 2
for i in range(0, 38):                                                                      # двускатная крыша
    y = 42 + int(i * 0.85)
    w.box(hx0 - 4 + i, hx0 + i, y, y + 2, hz0 - 5, hz1 + 3, "roof"); w.box(hx1 - i, hx1 + 4 - i, y, y + 2, hz0 - 5, hz1 + 3, "roof")
    if hx0 + i < hx1 - i:
        w.box(hx0 + i, hx1 - i, y, y + 1, hz0, hz1, "cream")
    w.box(hx0 - 4 + i, hx0 - 2 + i, y, y + 2, hz0 - 6, hz0 - 5, "white"); w.box(hx1 + 2 - i, hx1 + 4 - i, y, y + 2, hz0 - 6, hz0 - 5, "white")


def window(x0, x1, y0, y1, z, m="l_house"):
    w.box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, z - 1, z + 1, "white")
    w.light(x0, x1, y0, y1, z - 1, z, m)
    w.box((x0 + x1) // 2, (x0 + x1) // 2 + 1, y0, y1, z - 2, z - 1, "white"); w.box(x0, x1, (y0 + y1) // 2, (y0 + y1) // 2 + 1, z - 2, z - 1, "white")
    w.box(x0 - 2, x1 + 2, y0 - 3, y0 - 1, z - 4, z, "dwood")
    for x in range(x0 - 1, x1 + 2, 2):
        w.ball(x, y0, z - 3, 1, R.choice(["leaf", "leaf2", "leaf3"]), 0.6)


window(56, 70, 17, 32, hz0); window(mid + 16, mid + 28, 17, 32, hz0); window(mid - 6, mid + 6, 50, 60, hz0)
w.box(mid - 7, mid + 9, 4, 29, hz0 - 1, hz0, "white"); w.box(mid - 5, mid + 7, 4, 27, hz0 - 2, hz0 - 1, "red")
w.box(mid - 3, mid + 5, 17, 24, hz0 - 3, hz0 - 2, "w_warm"); w.box(mid + 5, mid + 6, 14, 16, hz0 - 3, hz0 - 2, "yellow")
w.box(mid - 9, mid + 11, 31, 33, hz0 - 10, hz0, "roof"); w.light(mid - 1, mid + 3, 29, 31, hz0 - 6, hz0 - 3, "l_bulb")
for i in range(3):
    w.box(mid - 8, mid + 10, 1, 5 - i * 1.4, hz0 - 5 - i * 4, hz0 - 1 - i * 4, "concrete")
w.box(hx0 + 10, hx0 + 18, 48, 78, hz0 + 22, hz0 + 30, "brick"); w.box(hx0 + 9, hx0 + 19, 76, 79, hz0 + 21, hz0 + 31, "brick2")
for x, z, r in ((44, 232, 6), (52, 229, 5), (112, 230, 6)):                                 # кусты
    w.ball(x, 4, z, r, "leaf", 0.75); w.ball(x + 1, 6, z - 1, r - 1, "leaf2", 0.45); w.ball(x, 6, z - 1, r, "leaf3", 0.05)

# ---------- фонарь-мачта ----------
def flood(x, z, h, face):
    w.box(x - 5, x + 6, 1, 3, z - 5, z + 6, "dsteel"); w.box(x, x + 2, 3, h, z, z + 2, "yellow")
    w.line((x - 4, 3, z), (x, 14, z), "yellow"); w.line((x + 5, 3, z), (x + 1, 14, z), "yellow")
    w.box(x - 9, x + 11, h, h + 2, z, z + 2, "dsteel")
    for dx in (-9, 2):
        w.box(x + dx, x + dx + 9, h + 2, h + 10, z, z + 3, "black")
        w.light(x + dx + 1, x + dx + 8, h + 3, h + 9, z - 1, z, face)


flood(-17, 306, 62, "l_flood")
flood(33, 306, 54, "l_flood")

# ---------- передний план: у краёв, середина свободна ----------
def cone(x, z, s=1.0):
    w.box(x - 5 * s, x + 6 * s, 1, 2, z - 5 * s, z + 6 * s, "orange")
    for i in range(int(13 * s)):
        r = 3.6 * s * (1 - i / (14.5 * s))
        w.cyl(x, 2 + i, z, r, 1, "white" if 4 * s < i < 8 * s else "orange")


def pallet(x, z, load):
    for i in range(0, 24, 5):
        w.box(x + i, x + i + 3, 4, 5, z, z + 18, "wood")
    for k in (0, 8, 16):
        w.box(x, x + 23, 1, 4, z + k, z + k + 2, "dwood")
    if load == "brick":
        for y in range(5, 19, 3):
            for zz in range(z, z + 18, 6):
                for i, xx in enumerate(range(x, x + 22, 6)):
                    if y > 13 and xx > x + 11:
                        continue
                    o = 3 if y // 3 % 2 else 0
                    w.box(xx + (o if xx + o < x + 18 else 0), xx + 5, y, y + 2, zz, zz + 5, R.choice(["brick", "brick2"]))
                    w.box(xx, xx + 5, y, y + 2, zz, zz + 5, "brick" if (i + y) % 2 else "brick2")
    else:
        for y in range(5, 17, 4):
            for zz in (z + 1, z + 10):
                for xx in (x + 1, x + 12):
                    w.box(xx, xx + 10, y, y + 3, zz, zz + 8, "sack"); w.box(xx + 1, xx + 9, y + 3, y + 4, zz + 1, zz + 7, "sack")
                    w.box(xx + 3, xx + 7, y, y + 3, zz - 1 if zz == z + 1 else zz, zz, "blue")


pallet(-80, 158, "brick"); pallet(-98, 184, "sack")
cone(-50, 150); cone(-39, 196, 0.9); cone(36, 222, 0.9)


def barrier(x, z):
    for dx in (0, 26):
        w.box(x + dx, x + dx + 2, 1, 17, z, z + 2, "dsteel"); w.box(x + dx - 1, x + dx + 3, 1, 2, z - 5, z + 7, "dsteel")
    for y in (6, 12):
        for i in range(28):
            w.box(x + i, x + i + 1, y, y + 4, z - 1, z, "red" if ((i + y) // 4) % 2 else "white")
    for dx in (0, 25):
        w.light(x + dx, x + dx + 3, 17, 20, z - 1, z + 2, "l_amber")


barrier(44, 176); barrier(-60, 296)


def mixer(x, z):                                                                            # бетономешалка
    for dx in (-8, 8):
        w.line((x + dx, 1, z - 5), (x + dx * 0.7, 14, z), "blue", 2); w.line((x + dx, 1, z + 6), (x + dx * 0.7, 14, z), "blue", 2)
    w.cyl(x + 11, 4, z + 5, 4, 2, "black", "x"); w.cyl(x - 12, 4, z + 5, 4, 2, "black", "x")
    for i in range(20):
        r = 8 - abs(i - 8) * 0.32 if i < 14 else 6.2 - (i - 14) * 0.45
        w.cyl(x - 2 - i * 0.35, 9 + i, z - i * 0.5, r, 1, "orange" if i not in (8, 9) else "dsteel")
    w.cyl(x - 9, 29, z - 10, 3.0, 1, "black")
    w.box(x + 7, x + 15, 11, 19, z - 3, z + 4, "yellow"); w.box(x + 9, x + 13, 13, 17, z - 4, z - 3, "dark")


mixer(9, 296)
for i, (dx, dy) in enumerate([(0, 0), (3, 0), (6, 0), (9, 0), (1.5, 2.5), (4.5, 2.5), (7.5, 2.5), (3, 5), (6, 5)]):      # трубы
    w.cyl(-80 + dx * 1.6, 3 + dy * 1.5, 262, 2.2, 40, "steel" if i % 2 else "rust", "z")
for i in range(9):                                                                          # пучок арматуры
    w.box(56 + i * 2 % 9, 57 + i * 2 % 9, 2 + i // 5, 3 + i // 5, 188, 226, "rust")
for z in (194, 206, 218):
    w.box(54, 68, 1, 2, z, z + 2, "wood"); w.box(55, 66, 4, 5, z, z + 1, "dsteel")
w.box(-70, -62, 1, 9, 190, 198, "yellow"); w.box(-69, -63, 9, 10, 191, 197, "dark")         # ящик с инструментом
w.cyl(-40, 1, 232, 5, 13, "blue"); w.cyl(-40, 13, 232, 4, 1, "l_cyan" if False else "dark")  # бочка
# мягкий свет из-за камеры: в кадр не попадает
w.light(-190, -110, 130, 200, 0, 2, "l_moon"); w.light(130, 190, 120, 170, 0, 2, "l_key")
# гирлянда от бытовки к дому
common.garland(w, (-44, 60, 222), (52, 62, 238), 11, 11, "l_string")
common.garland(w, (-32, 37, 246), (30, 50, 306), 11, 7, "l_string")


def lantern(x, z, y=1):
    w.box(x - 3, x + 4, y, y + 1, z - 3, z + 4, "dsteel"); w.box(x - 3, x + 4, y + 7, y + 8, z - 3, z + 4, "dsteel")
    for dx in (-3, 3):
        for dz in (-3, 3):
            w.box(x + dx, x + dx + 1, y, y + 8, z + dz, z + dz + 1, "dsteel")
    w.light(x - 1, x + 2, y + 1, y + 6, z - 1, z + 2, "l_lamp"); w.box(x - 1, x + 2, y + 8, y + 10, z, z + 1, "black")


for i in range(4):                                                                          # доски и фонарь слева спереди
    w.box(-64, -38 - i % 2, 1 + i * 2, 2 + i * 2, 104, 122, "wood" if i % 2 else "dwood")
    for z in range(104, 122, 5):
        w.box(-64, -38 - i % 2, 1 + i * 2, 2 + i * 2, z, z + 1, "dwood")
lantern(-44, 113, 8)
w.box(41, 58, 1, 9, 112, 122, "red"); w.box(41, 58, 6, 7, 111, 112, "dsteel"); w.box(47, 51, 5, 8, 110, 111, "steel")            # ящик с инструментом
w.box(43, 45, 9, 12, 116, 118, "black"); w.box(54, 56, 9, 12, 116, 118, "black"); w.box(43, 56, 12, 13, 116, 118, "black")
lantern(38, 128)
for k in range(110):                                                                        # щебень и листья
    x, z = R.uniform(-70, 70), R.uniform(70, 320)
    if abs(x) > (z + 30) * 0.2:
        w.dot(x, 1, z, R.choice(["concrete", "concrete2", "leaf2", "leaf3"]))

if __name__ == "__main__":
    out = sys.argv[1]
    spp = int(sys.argv[2]) if len(sys.argv) > 2 else 1200
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    w.render(out, dict(skyTop="#0c0a3a", skyMid="#33148c", skyLow="#c23bb0", sky=0.8, haze="#6a2fc0", hazeK=0.0016, hazeFrom=330.0, wet=1.0, stars=1.0),
             floor_kind=1, spp=spp, scale=scale)
