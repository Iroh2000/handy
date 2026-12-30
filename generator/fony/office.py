"""Фон «Офис»: проектное бюро вечером, закат над городом за стеклянной стеной.

python -X utf8 office.py <файл.webp> [лучей на точку] [масштаб]
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as c                                                                          # noqa: E402
from voxel import World                                                                     # noqa: E402

w = World(11)
R, M = w.rng, w.mat
M("floor", "#5d6172", floor=True)
M("wall", "#3b3f5e"); M("wall2", "#2c2f49"); M("ceil", "#34364c"); M("slat", "#8a5a36"); M("white", "#dfe2ea", rough=0.5); M("paper", "#ece8dc")
M("steel", "#8e95a6", rough=0.3, metal=0.7); M("dsteel", "#3a3f50", rough=0.35, metal=0.5); M("dark", "#23222e", rough=0.5); M("black", "#121119", rough=0.35)
M("wood", "#b07a45", rough=0.4); M("dwood", "#6b4426", rough=0.5); M("yellow", "#f0a818", rough=0.45); M("orange", "#ee5a14", rough=0.5); M("red", "#c02a22")
M("teal", "#1f7f86"); M("teal2", "#186068"); M("rug", "#27406e"); M("rug2", "#d98a2b"); M("pot", "#d9d4cc", rough=0.4); M("soil", "#3a281c")
M("leaf", "#2f6b33"); M("leaf2", "#4d9a45"); M("leaf3", "#8bbf4d"); M("blueprint", "#1c4fa0"); M("cork", "#a8794a"); M("glass", "#22304a", rough=0.05)
for i, k in enumerate(("#c8452f", "#2f6fb8", "#e0a02c", "#3f9468", "#d8d2c4")):
    M(f"bk{i + 1}", k)
c.city_mats(w)
M("s_line", "#7fe9ff", 2.6); M("s_line2", "#ffb35c", 2.6); M("s_line3", "#ff6fc0", 2.4); M("s_green", "#6dffa0", 2.2)
M("l_led", "#ffe2bd", 15, lamp=True); M("l_pend", "#ffb765", 60, lamp=True); M("l_scr", "#2f7fd6", 5.5, lamp=True); M("l_desk", "#ffa850", 62, lamp=True)
M("l_pink", "#ff2fae", 13, lamp=True); M("l_cyan", "#18d8ff", 11, lamp=True); M("l_fill", "#9a8cff", 9, lamp=True); M("l_warm", "#ffb27a", 11, lamp=True)
M("l_sun", "#ff8a4a", 5, lamp=True)

X, TOP, BACK = 90, 112, 312                                            # половина ширины, потолок, задняя стена

# ---------- город за окном ----------
for x in range(-250, 250, 23):
    h = int(R.integers(50, 120))
    c.tower(w, x, x + int(R.integers(16, 25)), 650, h, R.choice(["t1", "t2", "t3"]), p=0.5, cw=1, ch=2, depth=30)
for x0, x1, z, h, wall in ((-190, -150, 520, 118, "t3"), (-142, -112, 480, 88, "t1"), (-104, -72, 560, 140, "t2"), (-62, -34, 500, 96, "t3"), (-26, 6, 570, 152, "t1"),
                           (14, 44, 490, 82, "t2"), (52, 84, 545, 128, "t3"), (92, 124, 480, 100, "t1"), (134, 176, 530, 134, "t2")):
    c.tower(w, x0, x1, z, h, wall, p=0.55, mix=(5, 4, 2, 1, 1, 2))
    c.roof(w, x0, x1, z, h + 2, 18)
c.board(w, -58, 62, 498, 20, 22, "n_cyan", "n_pink", c.helmet_face(20, 22))
for x, z, y0, y1, m in ((-105, 559, 40, 136, "n_pink"), (6, 569, 50, 148, "n_cyan"), (91, 479, 30, 96, "n_vio")):
    w.box(x, x + 1, y0, y1, z - 1, z, m)
ky = 118                                                               # кран вдали
w.box(-3 + 28, 0 + 28, 0, ky + 20, 456, 459, "yellow"); w.box(-40, 58, ky, ky + 3, 456, 458, "yellow")
for x in range(-40, 56, 6):
    w.box(x, x + 3, ky + 1, ky + 2, 455, 458, None)
w.line((26, ky + 20, 457), (-30, ky + 3, 457), "dsteel"); w.line((26, ky + 20, 457), (54, ky + 3, 457), "dsteel")
w.box(26, 28, ky + 20, ky + 22, 456, 458, "n_red"); w.box(-41, -39, ky, ky + 2, 456, 458, "n_red"); w.box(-20, -19, 84, ky, 457, 458, "dsteel")

# ---------- комната ----------
w.box(-X - 4, X + 4, 0, 1, 0, BACK + 4, "floor")
w.box(-X - 4, -X, 1, TOP, 0, BACK, "wall"); w.box(X, X + 4, 1, TOP, 0, BACK, "wall")
w.box(-X - 4, X + 4, TOP, TOP + 4, 20, BACK + 6, "ceil")
for z in range(40, BACK, 34):                                          # балки и трубы под потолком
    w.box(-X, X, TOP - 5, TOP, z, z + 5, "wall2")
w.cyl(-52, TOP - 12, 40, 4, BACK - 44, "steel", "z"); w.cyl(60, TOP - 9, 40, 2, BACK - 44, "orange", "z")
for x in range(-X, X + 1, 36):                                         # стеклянная стена
    w.box(x - 1, x + 2, 1, TOP, BACK - 1, BACK + 2, "black")
for y in (1, 34, 84):
    w.box(-X, X, y, y + 2, BACK - 1, BACK + 1, "black")
w.box(-X, X, 1, 9, BACK - 8, BACK - 2, "slat"); w.box(-X, X, 9, 10, BACK - 9, BACK - 2, "wood")          # подоконник
for x in range(-X, X, 5):
    w.box(x, x + 1, 1, 9, BACK - 9, BACK - 8, "dwood")
for x, r in ((-74, 6), (-20, 5), (30, 6), (72, 7)):
    c.plant(w, x, BACK - 5, y=10, r=r, tall=r + 5)
for z0 in (60, 128, 196, 262):                                         # линейные светильники
    for x in (-34, 28):
        w.box(x - 1, x + 7, TOP - 14, TOP - 12, z0, z0 + 36, "black"); w.light(x, x + 6, TOP - 15, TOP - 14, z0 + 1, z0 + 35, "l_led")
        for z in (z0 + 3, z0 + 32):
            w.box(x + 2, x + 3, TOP - 12, TOP, z, z + 1, "black")

# ---------- левая стена: рейки, стеллаж, неон ----------
for z in range(150, 236, 4):
    w.box(-X, -X + 2, 1, TOP - 6, z, z + 2, "slat")
for y in range(1, 82, 16):
    w.box(-X, -X + 14, y, y + 2, 240, 300, "wood")
    for z in (240, 269, 298):
        w.box(-X, -X + 14, y, y + 16 if y < 65 else y + 2, z, z + 2, "dwood")
    if y < 65:
        for z0 in (242, 271):
            z = z0
            while z < z0 + 25:                                         # папки торцом к комнате
                t = int(R.integers(2, 5))
                if R.random() < 0.82:
                    k = int(R.integers(9, 14)); m = R.choice(["bk1", "bk2", "bk3", "bk4", "bk5"])
                    w.box(-X + 2, -X + 12, y + 2, y + 2 + k, z, min(z + t, z0 + 26), m); w.box(-X + 11, -X + 13, y + 4, y + 7, z, min(z + t, z0 + 26) - 1, "paper")
                z += t
c.plant(w, -X + 8, 262, y=82, r=6, tall=9)

# ---------- правая стена: доска с чертежами, кофе ----------
w.box(X - 2, X, 34, 80, 196, 262, "cork"); w.box(X - 3, X, 33, 35, 195, 263, "wood"); w.box(X - 3, X, 79, 81, 195, 263, "wood")
for z, y, dz, dy, m in ((200, 52, 24, 22, "blueprint"), (228, 58, 14, 18, "paper"), (246, 50, 13, 20, "blueprint"), (204, 38, 12, 11, "yellow"), (222, 38, 9, 12, "white"), (236, 38, 12, 9, "teal")):
    w.box(X - 3, X - 2, y, y + dy, z, z + dz, m)
    if m == "blueprint":
        for q in range(y + 3, y + dy - 2, 4):
            w.box(X - 4, X - 3, q, q + 1, z + 2, z + dz - 2 - q % 5, "white")
w.box(X - 18, X, 1, 26, 270, 304, "teal"); w.box(X - 19, X, 26, 28, 269, 305, "wood")                     # кофейный уголок
for z in (281, 292):
    w.box(X - 19, X - 18, 2, 25, z, z + 1, "teal2")
w.box(X - 16, X - 4, 28, 44, 276, 288, "dsteel"); w.box(X - 17, X - 16, 38, 42, 278, 286, "n_amber"); w.box(X - 15, X - 13, 28, 32, 280, 284, "white")
for i in range(4):
    w.cyl(X - 13, 28, 292 + i * 3, 1.4, 3, ["white", "red", "yellow", "teal"][i])


# ---------- столы ----------
def screen(x, y, z, bw, bh, kind):
    """Монитор экраном к зрителю"""
    w.box(x - 1, x + bw + 1, y - 1, y + bh + 1, z + 1, z + 3, "black"); w.light(x, x + bw, y, y + bh, z, z + 1, "l_scr")
    w.box(x + bw // 2 - 1, x + bw // 2 + 1, y - 6, y, z + 1, z + 3, "dsteel"); w.box(x + bw // 2 - 4, x + bw // 2 + 4, y - 6, y - 5, z - 1, z + 4, "dsteel")
    if kind == "code":
        for j in range(y + 2, y + bh - 1, 2):
            a = x + 2 + int(R.integers(0, 3)) * 2
            while a < x + bw - 4:
                n = int(R.integers(2, 6)); w.box(a, min(a + n, x + bw - 2), j, j + 1, z - 1, z, R.choice(["s_line", "s_line2", "s_line3", "s_green"])); a += n + 1
                if R.random() < 0.35:
                    break
    else:                                                               # чертёж дома
        def draw(d, k):
            W, H, t = bw * k, bh * k, int(k * 1.2)
            d.rectangle((W * .2, H * .45, W * .8, H * .88), outline=255, width=t); d.line((W * .12, H * .47, W * .5, H * .12, W * .88, H * .47), fill=255, width=t)
            d.rectangle((W * .44, H * .62, W * .58, H * .88), outline=255, width=t); d.line((W * .05, H * .93, W * .95, H * .93), fill=255, width=t)
        w.picture(x, y, z - 1, bw, bh, "s_line", draw)


def chair(x, z, m):
    w.box(x - 6, x + 7, 11, 13, z - 6, z + 6, m); w.box(x - 6, x + 7, 15, 29, z - 8, z - 6, m); w.box(x - 5, x + 6, 28, 30, z - 8, z - 6, m)
    w.box(x, x + 1, 3, 11, z, z + 1, "steel"); w.box(x - 1, x + 2, 12, 17, z - 7, z - 6, "dsteel")
    for dx, dz in ((-6, 0), (6, 0), (0, -6), (0, 5), (-4, -4), (4, -4)):
        w.line((x, 3, z), (x + dx, 2, z + dz), "dsteel"); w.box(x + dx, x + dx + 1, 1, 2, z + dz, z + dz + 1, "black")


def desk(x0, x1, z, screens):
    w.box(x0, x1, 19, 21, z, z + 22, "wood"); w.box(x0, x1, 18, 19, z + 1, z + 21, "dwood")
    for x in (x0 + 1, x1 - 3):
        w.box(x, x + 2, 1, 18, z + 2, z + 4, "black"); w.box(x, x + 2, 1, 18, z + 18, z + 20, "black")
    w.box(x1 - 14, x1 - 3, 3, 18, z + 3, z + 19, "white")
    for y in (7, 12):
        w.box(x1 - 14, x1 - 3, y, y + 1, z + 2, z + 3, "dsteel")
    for x, bw, kind in screens:
        screen(x, 28, z + 13, bw, 16, kind); w.box(x + 3, x + bw - 3, 21, 22, z + 4, z + 8, "dark"); w.box(x + bw, x + bw + 2, 21, 22, z + 5, z + 8, "white")


def lamp(x, y, z, s):
    w.box(x - 2, x + 3, y, y + 1, z - 2, z + 3, "yellow"); w.line((x, y, z), (x + 3 * s, y + 9, z), "yellow"); w.line((x + 3 * s, y + 9, z), (x - 4 * s, y + 15, z), "yellow")
    w.box(x - 4 * s - 3, x - 4 * s + 3, y + 14, y + 16, z - 2, z + 3, "yellow"); w.light(x - 4 * s - 2, x - 4 * s + 2, y + 13, y + 14, z - 1, z + 2, "l_desk")


desk(-82, -28, 226, ((-76, 24, "code"), (-49, 16, "code")))
lamp(-80, 21, 236, -1); chair(-60, 216, "teal"); c.books(w, -34, -29, 21, 238, 8, 6)
w.cyl(-46, 21, 230, 1.6, 4, "red")
desk(30, 84, 240, ((36, 28, "plan"),))
lamp(74, 21, 250, 1); chair(52, 230, "orange"); w.cyl(33, 21, 246, 2, 5, "white")
for i in range(4):
    w.line((33 + i % 2, 25, 246), (31 + i * 1.5, 31, 246 + i), ["yellow", "red", "teal", "black"][i])
# стол с макетом дома у окна
w.box(-20, 22, 15, 17, 272, 294, "white"); w.box(-17, 19, 1, 15, 281, 285, "dsteel")
w.box(-15, 0, 17, 19, 275, 291, "leaf2"); w.box(-12, -3, 19, 28, 278, 288, "paper")
for i in range(5):
    w.box(-13 + i, -2 - i, 28 + i, 29 + i, 277, 289, "red")
w.box(-10, -8, 22, 25, 277, 278, "w_warm"); w.box(-6, -4, 22, 25, 277, 278, "w_warm")
for y in range(17, 38, 5):
    w.box(4, 16, y, y + 1, 276, 290, "white")
    for x in (4, 9, 15):
        w.box(x, x + 1, y, y + 5, 276, 277, "dsteel")
w.box(1, 2, 17, 48, 280, 281, "yellow"); w.box(-8, 14, 45, 46, 280, 281, "yellow"); w.box(-6, -5, 36, 45, 280, 281, "black")
for x, z in ((-56, 236), (56, 250), (1, 282)):                          # подвесные лампы над столами
    w.box(x, x + 1, 74, TOP, z, z + 1, "black"); w.cyl(x, 66, z, 7, 8, "orange" if x else "yellow", r2=2); w.light(x - 2, x + 3, 64, 66, z - 2, z + 3, "l_pend")

# неон и ковёр
w.box(-86, -85, 84, 88, 236, 237, "dsteel")
c.board(w, -85, 62, 304, 30, 26, "n_pink", "n_cyan", c.helmet_face(30, 26)); w.light(-85, -55, 60, 61, 302, 304, "l_pink")
for x in range(-46, 47):
    for z in range(150, 206):
        if (x / 46) ** 2 + ((z - 178) / 28) ** 2 < 1:
            e = max(abs(x) / 46, abs(z - 178) / 28); r = ((x / 46) ** 2 + ((z - 178) / 28) ** 2) ** 0.5
            w.dot(x, 0, z, "rug2" if 0.80 < r < 0.88 or abs(r - 0.5) < 0.03 else "rug")

# ---------- передний план у краёв ----------
c.palm(w, -56, 138, h=44); c.plant(w, -44, 122, r=6, tall=9, pot="orange")
w.box(48, 74, 1, 13, 128, 152, "teal"); w.box(48, 74, 13, 15, 128, 152, "teal2"); w.box(70, 76, 13, 29, 126, 154, "teal")          # кресло
w.box(46, 72, 12, 20, 126, 130, "teal"); w.box(46, 72, 12, 20, 150, 154, "teal"); w.box(64, 70, 15, 24, 134, 146, "orange")
for i, (y, m) in enumerate(((1, "wood"), (3, "bk1"), (5, "bk2"), (7, "bk5"))):                                                       # книги стопкой
    w.box(40 + i % 2, 51 + i % 2, y, y + 2, 112 + i % 2, 122, m); w.box(41 + i % 2, 50, y, y + 1, 111 + i % 2, 112 + i % 2, "paper")
w.cyl(45, 9, 116, 1.8, 4, "white")
for i in range(5):                                                      # рулоны чертежей в корзине
    w.cyl(-66 + i * 2.4, 1, 172 + (i * 7) % 5, 1.5, 22 + (i * 5) % 9, "paper" if i % 2 else "blueprint")
w.cyl(-61, 1, 174, 7, 11, "dwood")
# мягкий свет из-за камеры, в кадр не попадает
w.light(-60, -20, 88, 104, 0, 2, "l_fill"); w.light(20, 60, 88, 104, 0, 2, "l_warm")

if __name__ == "__main__":
    out = sys.argv[1]
    spp = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    w.render(out, dict(skyTop="#2a2470", skyMid="#d0508a", skyLow="#ffa04a", sky=0.9, haze="#d8607a", hazeK=0.0018, hazeFrom=360.0, stars=0.4),
             floor_kind=3, spp=spp, scale=scale, exposure=1.45)
