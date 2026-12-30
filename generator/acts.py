"""Handy: scenki (kopie, pisze, zbroi, lowi ryby...). Uzycie: python acts.py <katalog>   (zwykle ../assets/handy)
Plotno 420 px (ta sama skala co w handy.py: 240 px = 100 px w panelu, wiec 420 px = 175 px).
Grunt 42 px nad dolna krawedzia. Pliki: <nazwa>_<nr>.png"""
import math, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import handy as hd
from handy import rot, SS, SCALE, ORANGE, BLACK, WHITE, LEG_H, BW, BD, BH, YAW0

N, GROUND = 420, 42
WOOD, DWOOD, STEEL, DARK = (165, 110, 62), (120, 78, 45), (150, 158, 170), (62, 66, 78)
SOIL, RUST, PAPER = (112, 76, 48), (150, 84, 58), (238, 236, 226)
RED, BLUE, GREEN, YEL, PINK = (214, 62, 58), (62, 128, 214), (76, 176, 88), (246, 200, 62), (236, 110, 170)


class Scn(hd.Scene):
    def bar(self, a, b, w, color, layer=3):
        """Skosny pret: czworokat o szerokosci w miedzy punktami 3D."""
        p, q = rot(a, self.yaw, self.roll), rot(b, self.yaw, self.roll)
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        pts = [(p[0] + nx, p[1] + ny, 0), (q[0] + nx, q[1] + ny, 0), (q[0] - nx, q[1] - ny, 0), (p[0] - nx, p[1] - ny, 0)]
        self.faces.append((layer * 1000 + (p[2] + q[2]) / 2, pts, color))

    def cube(self, x, y, z, s, color, layer=4):
        self.box(x - s / 2, x + s / 2, y - s / 2, y + s / 2, z - s / 2, z + s / 2, color, layer=layer)

    def render(self, shadow=(0, 6.4)):
        W = N * SS
        ox, oy = N / 2, N - GROUND
        img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        cx, cy, r = (ox + shadow[0] * SCALE) * SS, (oy + 2) * SS, shadow[1] * SCALE * SS
        ImageDraw.Draw(sh).ellipse((cx - r, cy - 1.7 * SCALE * SS, cx + r, cy + 1.7 * SCALE * SS), fill=(0, 0, 0, 95))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * SS)))
        def draw(im, faces):
            d = ImageDraw.Draw(im)
            for _, pts, col, *flat in sorted(faces, key=lambda f: f[0]):
                xy = [((ox + p[0] * SCALE) * SS, (oy - p[1] * SCALE) * SS) for p in pts]
                d.polygon(xy, fill=col + (255,))
                d.line(xy + [xy[0]], fill=(col if flat else tuple(int(c * 0.62) for c in col)) + (255,), width=max(1, SS // 2 + 1), joint="curve")
        glows = getattr(self, "glows", ())
        draw(img, [f for f in self.faces if not glows or f[0] < 8500])
        img = img.resize((N, N), Image.LANCZOS)
        for (x, y, z), r, col, al in glows:                                          # poswiata (luk spawalniczy)
            p = rot((x, y, z), self.yaw, self.roll)
            gx, gy, rr = ox + p[0] * SCALE, oy - p[1] * SCALE, r * SCALE
            m = Image.new("L", (N, N), 0)
            ImageDraw.Draw(m).ellipse((gx - rr, gy - rr, gx + rr, gy + rr), fill=al)
            g = Image.new("RGBA", (N, N), col + (0,))
            edge = Image.new("L", (N, N), 0)                                         # wygasza poswiate przy krawedzi kadru
            ImageDraw.Draw(edge).rectangle((34, 34, N - 35, N - 35), fill=255)
            g.putalpha(ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(rr * 0.45)), edge.filter(ImageFilter.GaussianBlur(15))))
            img.alpha_composite(g)
        if glows:                                                                    # iskry nad poswiata
            top = Image.new("RGBA", (W, W), (0, 0, 0, 0))
            draw(top, [f for f in self.faces if f[0] >= 8500])
            img.alpha_composite(top.resize((N, N), Image.LANCZOS))
        return img


def man(face="normal", yaw=YAW0, roll=0.0, bob=0.0, armL=0.0, armR=0.0, look=0.0, br=0.0, legs=(0, 0, 0, 0), eyex=0.0, hat=True):
    """Korpus; armL/armR = przesuniecie w gore albo None (reka rysowana osobno)."""
    sc = Scn(yaw, roll)
    if look > 0:
        look *= 0.25
    yb = LEG_H + bob
    bh = BH * (1 + br)
    hd.body(sc, yb, bh, bob, armL, armR, (legs[0], legs[3]))
    if eyex:                                                                         # spojrzenie w bok
        for sx in (-2.45, 2.45):
            y = yb + bh * hd.FACE + look
            sc.box(sx + eyex - 0.48, sx + eyex + 0.48, y - 1, y + 1, BD / 2, BD / 2 + 0.16, BLACK, layer=1)
    else:
        hd.eyes(sc, face, yb + bh * hd.FACE + look, bh)
    hd.mustache(sc, yb + bh * hd.FACE + look * 0.5)
    if hat:
        hd.helmet(sc, yb + bh, BW)
    return sc


def hand(sc, x, y, z=4.2, layer=5):
    sc.box(x - 1.0, x + 1.0, y - 0.9, y + 0.9, z - 1.4, z + 1.0, ORANGE, layer=layer)


def dig():
    # (ostrze x,y ; gorny koniec trzonka x,y ; ramie ; roll)
    K = [((9.6, 3.2), (6.2, 10.6), 1.2, 0), ((9.6, 1.0), (6.6, 8.6), 0.2, -2), ((9.8, -0.4), (7.0, 7.2), -0.8, -4),
         ((9.6, 0.4), (6.0, 6.6), -0.6, -3), ((9.4, 3.4), (4.8, 8.0), 0.6, 0), ((8.8, 7.6), (4.6, 9.0), 2.0, 2),
         ((8.6, 9.2), (4.8, 9.2), 2.6, 3), ((9.0, 6.4), (5.4, 10.4), 2.0, 1)]
    fr = []
    for i, (b, t, arm, roll) in enumerate(K):
        sc = man("normal" if i not in (2, 3) else "happy", roll=roll, armR=None, armL=arm * 0.4)
        for x, w, h in ((8.2, 1.5, 0.7), (9.8, 1.9, 0.35), (11.2, 1.3, 1.0)):       # dolek z ziemia
            sc.box(x - w / 2, x + w / 2, 0, h, 1.0, 3.4, SOIL, layer=2)
        sc.bar((b[0], b[1] + 1.4, 2.4), (t[0], t[1], 2.4), 0.55, WOOD, layer=4)
        k = max(0.0, min(1.0, (6.9 - t[0]) / (b[0] - t[0])))
        gx, gy = t[0] + (b[0] - t[0]) * k, t[1] + (b[1] + 1.4 - t[1]) * k
        sc.box(gx - 1.2, gx + 0.8, gy - 1.2, gy + 1.2, 1.2, 3.4, ORANGE, layer=4.5)
        sc.box(b[0] - 0.9, b[0] + 0.9, max(0.2, b[1]), max(0.2, b[1]) + 1.9, 2.2, 2.6, STEEL, layer=5)
        if 3 <= i <= 5:
            sc.cube(b[0], b[1] + 2.0, 2.6, 1.2, SOIL, 6)
        if i in (6, 7, 0):                                                           # ziemia leci
            k = (6, 7, 0).index(i)
            for j in range(4):
                sc.cube(8.4 + j * 0.8 + k * 0.5, 11.6 + (j % 2) * 1.1 - k * k * 1.6 + k * 0.6, 2.4, 0.65 + 0.12 * (j % 3), SOIL, 6)
        fr.append(sc.render())
    return fr


def desk(sc):
    sc.box(-8.0, 8.0, 3.4, 4.1, 3.6, 8.0, WOOD, layer=3)
    for x in (-7.4, 7.4):
        sc.box(x - 0.45, x + 0.45, 0, 3.4, 7.0, 7.8, DWOOD, layer=3)


def write():
    fr = []
    for i in range(8):
        s = math.sin(2 * math.pi * i / 4)
        sc = man("normal", roll=0.6 * s, look=-0.45, armR=None, armL=None)
        desk(sc)
        sc.box(-3.6, 2.4, 4.1, 4.2, 4.4, 7.6, PAPER, layer=4)
        for r in range(4):                                                           # przybywa linijek
            if i // 2 >= r:
                L = 4.6 if i // 2 > r else (2.3 if i % 2 == 0 else 4.6)
                sc.box(-3.1, -3.1 + L - 0.5 * (r % 2), 4.2, 4.22, 4.8 + r * 0.7, 5.05 + r * 0.7, (70, 80, 120), shade=False, layer=5)
        px, pz = -3.1 + (2.3 if i % 2 == 0 else 4.4), 4.9 + (i // 2) * 0.7
        sc.bar((px, 4.3, pz), (px + 1.5, 7.2 + 0.3 * s, pz), 0.5, YEL, layer=6)
        sc.box(px + 0.3, px + 2.1, 4.9 + 0.2 * s, 6.3 + 0.2 * s, pz - 0.7, pz + 0.7, ORANGE, layer=7)
        hand(sc, -5.6, 5.0, 5.2)
        sc.box(5.0, 6.4, 4.1, 5.9, 4.6, 6.0, BLUE, layer=5)                          # kubek
        fr.append(sc.render())
    return fr


def laptop():
    fr = []
    cols = (GREEN, BLUE, YEL, PINK)
    for i in range(8):
        s = 1 if i % 2 else -1
        sc = man("normal" if i != 6 else "sleep", bob=0.12 * (i % 2), look=1.0, armR=None, armL=None)
        desk(sc)
        hand(sc, -4.6, 5.0 + 0.45 * s, 4.6)
        hand(sc, 4.6, 5.0 - 0.45 * s, 4.6)
        sc.box(-3.3, 3.3, 4.1, 4.4, 4.4, 7.2, DARK, layer=6)
        sc.box(-3.3, 3.3, 4.4, 6.9, 6.9, 7.2, STEEL, layer=7)
        sc.box(-0.55, 0.55, 5.1, 6.2, 7.2, 7.25, (255, 232, 170), shade=False, layer=8)
        for j in range(4):                                                           # »kod« ulatuje w gore
            p = ((i + j * 2) % 8) / 8
            sc.box(-6 + j * 3.6 + s * 0.2, -6 + j * 3.6 + 1.6 - 0.35 * (j % 2), 10.6 + p * 5, 11.0 + p * 5, 0, 0.3, cols[j], shade=False, layer=6)
        fr.append(sc.render())
    return fr


def rebar():
    """Zbrojarz: duza siatka rosnie pret po precie, wezly wiaze haczykiem (3 klatki na pret + 2 radosc)."""
    fr = []
    ys, xs = (1.6, 4.7, 7.8, 10.9), (8.6, 10.4, 12.2, 14.0)
    for i in range(14):
        k, ph = divmod(i, 3)
        joy = i >= 12
        ty = ys[min(k, 3)]
        hy = max(3.6, min(10.4, ty + 0.4))                                           # wysokosc dloni
        h = (i % 2) if joy else 0
        sc = man("happy" if joy else "normal", armL=2.4 * h, armR=None if not joy else 1.2 + 1.4 * h, bob=0.5 * h)
        for x in xs:
            sc.box(x - 0.27, x + 0.27, 0, 12.6, 1.6, 2.1, RUST, layer=2)
        for j in range(4 if joy else k):
            sc.box(7.7, 14.6, ys[j] - 0.27, ys[j] + 0.27, 2.1, 2.6, STEEL, layer=3)
            for x in xs:                                                             # zawiazane wezly
                sc.cube(x, ys[j], 2.8, 0.5, DARK, 4)
        if not joy:
            y = ty + (1.1 if ph == 0 else 0)
            sc.box(7.7, 14.6, y - 0.27, y + 0.27, 2.1, 2.6, STEEL, layer=3)
            node = (xs[1], ty, 3.2)
            hx = 6.9 if ph else 6.5
            sc.box(5.4, hx + 0.9, hy - 1.1, hy + 1.1, 1.8, 4.0, ORANGE, layer=6)      # reka
            tip = (node[0] - (0.0 if ph else 1.0), node[1] + (0.1 if ph else 1.3), 3.2)
            mid = (hx + 1.9, hy + (tip[1] - hy) * 0.45, 3.2)
            sc.bar((hx + 0.3, hy, 3.4), mid, 0.95, RED, layer=7)                      # raczka
            sc.bar(mid, tip, 0.42, WHITE, layer=7)                                   # haczyk
            c = 1 if ph != 2 else -1                                                 # krecenie drutem
            sc.bar(tip, (tip[0] + 0.75, tip[1] + 0.35 * c, 3.2), 0.42, WHITE, layer=7)
            sc.bar((tip[0] + 0.75, tip[1] + 0.35 * c, 3.2), (tip[0] + 0.6, tip[1] + 1.05 * c, 3.2), 0.42, WHITE, layer=7)
            if ph == 2:
                for dx, dy in ((1.3, 1.3), (-1.2, 1.3), (1.3, -1.3), (-1.2, -1.3)):
                    sc.cube(node[0] + dx, node[1] + dy, 3.4, 0.55, YEL, 8)
        for x in (-8.6, -9.4, -10.2):                                                # wiazka pretow obok
            sc.box(x - 0.2, x + 0.2, 0.1, 0.5, -2.0, 5.0, RUST, layer=0)
        fr.append(sc.render())
    return fr


def hammer():
    A = [(3.2, (8.2, 13.2), 0), (3.0, (8.8, 12.6), 1), (1.4, (10.4, 9.0), -1), (-0.6, (10.6, 5.3), -3), (-0.4, (10.6, 5.6), -2), (1.4, (9.8, 9.6), 0)]
    fr = []
    for i, (arm, h, roll) in enumerate(A):
        sc = man("happy" if i in (3, 4) else "normal", roll=roll, armR=None)
        sc.box(8.6, 11.4, 0, 2.0, 0.6, 3.0, DWOOD, layer=2)                          # pien + kowadlo
        sc.box(7.9, 12.1, 2.0, 3.9, 0.8, 2.8, DARK, layer=3)
        sc.box(9.2, 11.8, 3.9, 4.3, 1.4, 2.2, (255, 120, 50) if i in (3, 4) else (214, 84, 46), layer=4)
        hy = LEG_H + 3.4 + arm
        sc.bar((6.4, hy, 2.0), (h[0], h[1], 2.0), 0.6, WOOD, layer=4)
        sc.box(5.6, 7.6, hy - 1.2, hy + 1.2, 0.9, 3.0, ORANGE, layer=4.5)
        sc.box(h[0] - 0.9, h[0] + 0.9, h[1] - 0.8, h[1] + 0.8, 1.2, 2.8, STEEL, layer=5)
        if i in (3, 4):
            r = 1.8 if i == 3 else 3.0
            for a in (15, 50, 90, 130, 165):
                sc.cube(10.5 + r * math.cos(math.radians(a)) * 0.75, 4.8 + r * math.sin(math.radians(a)), 3, 0.5, YEL, 6)
        fr.append(sc.render())
    return fr


def read():
    fr = []
    for i in range(10):
        sc = man("normal" if i != 5 else "sleep", armL=None, armR=None, look=0.35, bob=0.05 * (i % 2))
        y0, y1 = 2.6, 6.0
        sc.box(-3.9, -0.1, y0, y1, 4.2, 4.6, RED, layer=3)                           # okladka od tylu
        sc.box(0.1, 3.9, y0, y1, 4.2, 4.6, RED, layer=3)
        sc.box(-0.25, 0.25, y0, y1, 4.1, 4.75, (150, 36, 36), layer=4)
        sc.box(-3.6, 3.6, y1, y1 + 0.25, 3.7, 4.3, PAPER, layer=3)
        sc.box(1.2, 2.9, y0 + 2.0, y0 + 2.5, 4.6, 4.63, YEL, shade=False, layer=4)
        if i in (7, 8, 9):                                                           # przewraca kartke
            x = (2.4, 0.0, -2.4)[i - 7]
            sc.bar((0, y1 + 0.2, 4), (x, y1 + 2.2 - abs(x) * 0.35, 4), 0.35, PAPER, layer=3)
        hand(sc, -4.6, 4.2, 4.6)
        hand(sc, 4.6, 4.2, 4.6)
        fr.append(sc.render())
    return fr


def coffee():
    U = (0, 0, 0, 0.5, 1, 1, 1, 0.5, 0, 0)
    fr = []
    for i, u in enumerate(U):
        sc = man("sleep" if u == 1 else "normal", armR=None, roll=1.5 * u)
        x, y = 5.6 - 3.0 * u, 4.4 + 0.7 * u
        sc.box(x - 1.2, x + 1.2, y, y + 2.4, 4.0, 6.0, WHITE, layer=4)
        sc.box(x - 0.9, x + 0.9, y + 2.4, y + 2.45, 4.3, 5.7, (90, 54, 32), shade=False, layer=5)
        hand(sc, x + 1.9, y + 1.0, 4.8, layer=5)
        for j in range(3):                                                           # para
            p = ((i + j * 3.3) % 10) / 10
            if u < 1:
                sc.cube(x - 0.6 + j * 0.6 + 0.35 * math.sin(p * 9 + j), y + 3.2 + p * 3.4, 5, 0.55 * (1 - p) + 0.15, (225, 230, 240), 6)
        fr.append(sc.render())
    return fr


def party():
    cols = (RED, BLUE, GREEN, YEL, PINK)
    fr = []
    for i in range(10):
        t = 2 * math.pi * i / 5
        j = max(0, math.sin(t))
        sc = man("happy", yaw=YAW0 + 10 * math.sin(math.pi * i / 5), roll=3 * math.sin(math.pi * i / 5), bob=1.3 * j, armL=2.2 + 1.2 * j, armR=2.2 + 1.2 * j, hat=False)
        top = LEG_H + 1.3 * j + BH
        for k, w in enumerate((3.0, 2.2, 1.4, 0.7)):                                 # czapeczka
            sc.box(-w / 2, w / 2, top + k * 0.85, top + (k + 1) * 0.85, -w / 2, w / 2, (BLUE, YEL)[k % 2], layer=1 + k * 0.1)
        sc.cube(0, top + 3.7, 0, 0.8, RED, 2)
        for k in range(16):                                                          # konfetti
            x = -11 + (k * 7.3) % 22
            y = 17 - ((k * 3.7 + i * 1.7) % 17)
            sc.cube(x + 0.5 * math.sin(i + k), y, 3 if k % 2 else -4, 0.6, cols[k % 5], 5 if k % 3 == 0 else -1)
        fr.append(sc.render())
    return fr


def lift():
    H = (0, 0, 0.5, 1, 1, 1, 1, 0.5)
    fr = []
    for i, h in enumerate(H):
        shake = 0.15 * (-1) ** i if h == 1 else 0
        sc = man("happy" if h else "wide", armL=-0.6 + 7.2 * h, armR=-0.6 + 7.2 * h, roll=4 * shake)
        y = 4.6 + 10.4 * h + shake
        z = 3.4 * (1 - h)
        sc.bar((-10.2, y, z), (10.2, y, z), 0.45, STEEL, layer=3 if h < 1 else 2)
        for sx in (-1, 1):
            for x, r in ((8.6, 2.1), (9.6, 1.5)):
                sc.box(sx * x - 0.4, sx * x + 0.4, y - r, y + r, z - r * 0.8, z + r * 0.8, DARK if r > 2 else RED, layer=4)
        if h == 1:
            for sx in (-1, 1):
                sc.cube(sx * 4.2, 11.0 + (i % 2) * 0.9, 3, 0.5, (130, 200, 250), 5)
        fr.append(sc.render())
    return fr


def fish():
    fr = []
    for i in range(12):
        bite = i in (7, 8)
        catch = i in (9, 10)
        sc = man("wide" if bite else "happy" if catch else "normal" if i % 6 else "sleep", armR=0.6 if not catch else 2.2, bob=0.6 if catch else 0)
        sc.box(6.6, 12.2, 0.0, 0.12, 0.6, 6.6, (58, 140, 210), layer=1)              # przerebel / staw
        w = 0.5 * math.sin(i)
        sc.box(7.6 + w, 9.4 + w, 0.12, 0.14, 4.8, 5.1, (170, 215, 245), shade=False, layer=2)
        tip = (10.6, 12.6 if not catch else 14.0, 2.6)
        if bite:
            tip = (10.9, 11.4, 2.6)
        sc.bar((6.2, 4.8 if not catch else 6.6, 2.2), tip, 0.42, DWOOD, layer=4)
        by = 0.5 + 0.12 * math.sin(i * 1.6) if not bite else 0.0
        if catch:
            y = 6.6 + (i - 9)
            sc.bar(tip, (tip[0], y + 1, 3), 0.13, WHITE, layer=4)
            sc.box(tip[0] - 0.6, tip[0] + 0.6, y - 1.6, y + 1.0, 2.6, 3.3, (90, 190, 200), layer=5)
            s = 0.5 if i % 2 else -0.5
            sc.box(tip[0] - 0.5 + s, tip[0] + 0.5 + s, y - 2.6, y - 1.6, 2.8, 3.1, (70, 160, 180), layer=5)
            sc.box(tip[0] - 0.35, tip[0] - 0.05, y + 0.2, y + 0.5, 3.3, 3.32, BLACK, shade=False, layer=6)
        else:
            sc.bar(tip, (9.4, by + 0.6, 3.6), 0.13, WHITE, layer=4)
            sc.box(9.05, 9.75, by, by + 0.8, 3.2, 3.9, RED, layer=5)
        if bite or i == 9:
            for dx in (-1.6, 0.2, 1.8):
                sc.cube(9.4 + dx, 1.2 + (i - 6) * 0.6, 3.6, 0.45, (150, 210, 250), 6)
        fr.append(sc.render())
    return fr


def weld():
    """0-5: opuszcza maske i podnosi elektrode; 6-19: spawa (petla od klatki 6)."""
    fr = []
    MASK, GLASS = (58, 62, 74), (24, 62, 52)
    for i in range(20):
        on = i >= 6
        k = i - 6
        fl = (1.0, 0.55, 0.9, 0.35, 1.0, 0.7, 0.45)[k % 7] if on else 0               # migotanie luku
        sc = man("normal", armR=None, armL=0.2, roll=-1.0 if on else 0, hat=False)
        # stolik i dwie blachy
        for x in (8.9, 13.5):
            sc.box(x - 0.35, x + 0.35, 0, 2.6, 2.2, 2.9, DARK, layer=2)
        sc.box(8.0, 14.4, 2.6, 3.2, 0.8, 4.0, DWOOD, layer=2)
        sc.box(8.3, 14.1, 3.2, 3.8, 1.0, 3.8, STEEL, layer=3)
        sc.box(8.3, 14.1, 3.8, 6.0, 1.0, 1.6, STEEL, layer=3)
        wx = 9.2 + 2.6 * (k / 13 if on else 0)
        if on:                                                                       # spoina stygnie
            n = int((wx - 9.0) / 0.45)
            for j in range(n):
                hot = max(0, 1 - (n - j) / 6)
                sc.cube(9.0 + j * 0.45, 4.0, 1.9, 0.6, (int(96 + 159 * hot), int(100 + 60 * hot), int(110 - 60 * hot)), 4)
        # reka, uchwyt, elektroda
        lift = (3.0, 3.0, 2.4, 1.6, 0.8, 0.3)[i] if not on else 0
        hy = 7.0 + lift * 0.3
        sc.box(5.4, 7.9, hy - 1.1, hy + 1.1, 1.6, 3.8, ORANGE, layer=6)
        if i >= 2:
            tx, ty = wx + (0 if on else 0.4), 4.3 + lift
            mx, my = 8.6 + (wx - 9.2) * 0.35, hy + 0.3
            sc.bar((7.4, hy, 3.2), (mx, my, 3.2), 0.95, RED, layer=7)
            sc.bar((mx, my, 3.2), (tx, ty, 2.2), 0.4, (214, 206, 190), layer=7)
        # maska: na czole -> opada
        y = {0: 10.4, 1: 10.4, 2: 8.6, 3: 6.4}.get(i, 4.3)
        if i < 2:
            sc.box(-4.4, 4.4, 10.0, 10.9, -2.4, 4.6, MASK, layer=2)
        else:
            m = tuple(min(255, int(c + (190 - c * 0.3) * fl * 0.42)) for c in MASK)
            sc.box(-4.7, 4.7, y, y + 5.4, BD / 2, BD / 2 + 1.0, m, layer=5)
            sc.box(-4.7, 4.7, y + 5.0, y + 5.8, -2.6, BD / 2 + 1.0, MASK, layer=4)
            zf = BD / 2 + 1.0
            g = tuple(int(a + (b - a) * fl) for a, b in zip(GLASS, (190, 240, 255)))
            sc.box(-3.2, 3.2, y + 2.4, y + 4.3, zf, zf + 0.12, g, shade=False, layer=6)
            if on:                                                                   # odblask luku w szybce
                gx = -0.6 + 2.6 * (wx - 9.2) / 2.6
                sc.box(gx - 0.55, gx + 0.55, y + 2.6, y + 4.1, zf + 0.12, zf + 0.16, (255, 255, 255), shade=False, layer=7)
                sc.box(gx - 1.9, gx - 1.5, y + 2.6, y + 4.1, zf + 0.12, zf + 0.16, (225, 250, 255), shade=False, layer=7)
                sc.box(4.2, 4.7, y, y + 5.4, zf, zf + 0.1, tuple(int(130 + 125 * fl) for _ in range(3)), shade=False, layer=6)
            else:
                sc.box(-2.7, -1.6, y + 3.6, y + 4.0, zf + 0.12, zf + 0.16, (120, 170, 160), shade=False, layer=7)
        if on:
            for j in range(18):                                                      # iskry po paraboli
                t = ((k * 2 + j * 5) % 14) / 14
                a = math.radians(20 + (j * 47) % 145)
                v = 9 + (j * 3) % 6
                sx, sy = wx + v * math.cos(a) * t * 0.75, 4.2 + v * math.sin(a) * t - 9 * t * t
                if sy > 0.2 and sx < 14.6:
                    sc.cube(sx, sy, 4.4, 0.62 * (1 - t) + 0.16, (YEL, (255, 150, 50), (255, 250, 210))[j % 3], 9)
            for j in range(3):                                                       # dym
                t = ((k + j * 4.7) % 14) / 14
                sc.cube(wx + 0.5 * math.sin(k + j), 6.4 + t * 7, 1.2, 0.5 + 0.7 * t, (112, 116, 132), 1)
            sc.cube(wx, 4.2, 2.4, 0.9 + 0.4 * fl, (255, 255, 255), 8)
            sc.glows = [((wx, 4.2, 2.4), 4.0, (120, 190, 255), int(100 * fl) + 20), ((wx, 4.2, 2.4), 1.4, (240, 250, 255), int(150 * fl) + 60),
                        ((0.8, 7.0, 4.0), 3.2, (150, 210, 255), int(80 * fl))]
        fr.append(sc.render())
    return fr


def disc(sc, x, y, z, r, color, layer):
    pts = [rot((x + r * math.cos(math.pi * a / 8), y + r * math.sin(math.pi * a / 8), z), sc.yaw, sc.roll) for a in range(16)]
    sc.faces.append((layer * 1000 + pts[0][2], pts, color))


def watch():
    """0-3: wyciaga zegarek; 4-19: patrzy i przytupuje, raz spoglada na widza (petla od klatki 4)."""
    GOLD = (236, 184, 60)
    fr = []
    for i in range(20):
        u = min(1, i / 3)
        k = i - 4
        away = 10 <= k <= 13                                                         # »no i co?« — patrzy na widza
        tap = 0.9 if k >= 0 and k % 2 else 0
        sc = man("wide" if away else "normal", armR=None, armL=0.0 if not away else 1.0,
                   legs=(0, 0, 0, tap), eyex=0 if away or i < 2 else 0.95, look=0 if away or i < 2 else -0.35)
        x, y, z = 6.9 + 1.7 * u, 3.2 + 3.4 * u, 4.6
        for j in range(9):                                                           # lancuszek do kieszeni
            t = j / 8
            sc.cube(3.6 + (x - 3.6) * t, 3.6 + (y - 2.2 - 3.6) * t - 1.5 * math.sin(math.pi * t), 3.6, 0.42, GOLD, 4)
        sc.box(x - 3.2, x - 0.6, y - 2.6, y - 0.4, 2.4, 4.2, ORANGE, layer=5)          # reka
        if i >= 1:
            sc.box(x - 0.45, x + 0.45, y + 2.3, y + 3.3, z - 0.3, z + 0.1, GOLD, layer=6)
            disc(sc, x, y, z, 2.7, GOLD, 7)
            disc(sc, x, y, z + 0.1, 2.15, PAPER, 8)
            for a in range(0, 360, 90):
                sc.cube(x + 1.7 * math.cos(math.radians(a)), y + 1.7 * math.sin(math.radians(a)), z + 0.2, 0.3, DARK, 9)
            a = math.radians(90 - 360 * max(0, k) / 16)                              # duza wskazowka obiega tarcze
            sc.bar((x, y, z + 0.3), (x + 1.6 * math.cos(a), y + 1.6 * math.sin(a), z + 0.3), 0.36, BLACK, layer=10)
            sc.bar((x, y, z + 0.3), (x + 0.95, y + 0.55, z + 0.3), 0.42, RED, layer=10)
        fr.append(sc.render())
    return fr


def flag():
    """Macha czerwona choragiewka, zeby zwrocic uwage."""
    fr = []
    for i in range(8):
        t = 2 * math.pi * i / 8
        w = math.sin(t)
        hop = 0.7 * max(0, math.sin(2 * t))
        sc = man("wide", roll=-1.8 * w, bob=hop, armL=0.3, armR=None)
        hx, hy = 6.9 + 0.5 * w, 7.6 + hop
        sc.box(5.3, hx + 0.8, hy - 1.1, hy + 1.1, 0.6, 2.8, ORANGE, layer=5)
        a = math.radians(3 + 20 * w)                                                 # przechyl drzewca
        ux, uy = math.sin(a), math.cos(a)
        P = lambda d: (hx + ux * d, hy + uy * d)
        sc.bar((*P(-1.6), 3.0), (*P(7.6), 3.0), 0.42, WOOD, layer=6)
        sc.cube(*P(7.7), 3.0, 0.7, YEL, 7)
        def pt(d, k):                                                                # plotno: 4 pasy, fala biegnie od drzewca
            x, y = P(d)
            r = 0.55 * (k / 4) * math.sin(k * 1.5 - 2 * t) - 0.8 * (k / 4) * abs(w)
            return rot((x + uy * k * 0.98, y - ux * k * 0.98 * 0.6 + r, 3.0), sc.yaw, sc.roll)
        for k in range(4):
            sh = 1.0 + 0.16 * math.cos(k * 1.5 - 2 * t)
            col = tuple(min(255, int(c * sh)) for c in (222, 44, 44))
            sc.faces.append((7000 + k, [pt(7.2, k), pt(7.2, k + 1), pt(3.6, k + 1), pt(3.6, k)], col))
        fr.append(sc.render())
    return fr


ACTS = {"flag": flag, "weld": weld, "watch": watch, "dig": dig, "write": write, "laptop": laptop, "rebar": rebar, "hammer": hammer, "read": read,
        "coffee": coffee, "party": party, "lift": lift, "fish": fish}

def _one(a):
    out, k = a
    frames = ACTS[k]()
    for i, im in enumerate(frames):
        im.save(os.path.join(out, f"{k}_{i}.png"))
    return k, len(frames)


if __name__ == "__main__":
    from multiprocessing import Pool
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    with Pool(3) as p:
        print(p.map(_one, [(out, k) for k in ACTS]))
