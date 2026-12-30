"""Handy: figura z zaokraglonych bryl (PIL), kask, wasy, kamizelka i glowne pozy.
Uzycie: python handy.py <katalog>   (zwykle ../assets/handy)"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

SS = 4            # supersampling
OUT = 240         # rozmiar klatki
SCALE = 14.5      # px na jednostke
PITCH, YAW0 = 13.0, 24.0
ORANGE = (255, 146, 24)
HELMET = (246, 248, 252)
VEST, STRIPE = (206, 236, 44), (226, 230, 236)         # kamizelka odblaskowa
FACE = 0.70                         # wysokosc oczu (ulamek korpusu)
BLACK = (28, 20, 18)
WHITE = (235, 238, 245)
LIGHT = (0.30, 0.80, 0.75)
LL = math.sqrt(sum(c * c for c in LIGHT)); LIGHT = tuple(c / LL for c in LIGHT)

BW, BD, LEG_H, BH = 11.0, 5.6, 2.6, 7.4    # korpus: szerokosc, glebokosc, wysokosc nog, wysokosc korpusu


def rot(p, yaw, roll):
    x, y, z = p
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    x, y = x * c - y * s, x * s + y * c
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
    y, z = y * c - z * s, y * s + z * c
    return x, y, z


class Scene:
    def __init__(self, yaw, roll):
        self.yaw, self.roll, self.faces = yaw, roll, []

    def box(self, x0, x1, y0, y1, z0, z1, color, shade=True, layer=0):
        if color == ORANGE:                    # cialo, rece i nogi zaokraglone
            rounded(self, x0, x1, y0, y1, z0, z1, layer)
            return
        P = lambda x, y, z: rot((x, y, z), self.yaw, self.roll)
        # (wierzcholki, normalna)
        defs = [
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),     # przod
            ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),     # gora
            ([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], (1, 0, 0)),     # prawy bok
            ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),    # lewy bok
        ]
        for verts, n in defs:
            nn = rot(n, self.yaw, self.roll)
            if nn[2] <= 0.02:
                continue
            pts = [P(*v) for v in verts]
            depth = sum(p[2] for p in pts) / 4
            lam = max(0.0, nn[0] * LIGHT[0] + nn[1] * LIGHT[1] + nn[2] * LIGHT[2])
            f = 0.62 + 0.50 * lam
            col = tuple(min(255, int(c * f)) for c in color) if shade else color
            self.faces.append((layer * 1000 + depth, pts, col))

    def render(self):
        W = OUT * SS
        ox, oy = OUT / 2, OUT - 22         # punkt gruntu (0,0,0) na ekranie
        img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        # cien kontaktowy
        sh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        cx, cy = ox * SS, oy * SS + 2 * SS
        sd.ellipse((cx - 6.4 * SCALE * SS, cy - 1.7 * SCALE * SS, cx + 6.4 * SCALE * SS, cy + 1.7 * SCALE * SS), fill=(0, 0, 0, 95))
        sh = sh.filter(ImageFilter.GaussianBlur(4 * SS))
        img.alpha_composite(sh)
        d = ImageDraw.Draw(img)
        for depth, pts, col, *flat in sorted(self.faces, key=lambda f: f[0]):
            xy = [((ox + p[0] * SCALE) * SS, (oy - p[1] * SCALE) * SS) for p in pts]
            edge = col if flat else tuple(int(c * 0.62) for c in col)
            d.polygon(xy, fill=col + (255,))
            d.line(xy + [xy[0]], fill=edge + (255,), width=max(1, SS // 2 + 1), joint="curve")
        return img.resize((OUT, OUT), Image.LANCZOS)


def eyes(sc, face, yc, bh, wide=False):
    zf = BD / 2
    t = 0.16
    if face in ("normal", "wide"):
        w, h = (0.95, 2.0) if face == "normal" else (1.25, 2.9)
        for sx in (-1, 1):
            xc = sx * 2.45
            sc.box(xc - w / 2, xc + w / 2, yc - h / 2, yc + h / 2, zf, zf + t, BLACK, layer=1)
    elif face == "sleep":        # zamkniete oczy: kreska + opadajacy koniec
        for sx in (-1, 1):
            xc = sx * 2.45
            sc.box(xc - 1.3, xc + 1.3, yc + 0.35, yc + 0.85, zf, zf + t, BLACK, layer=1)
            ex = xc + sx * 1.3
            sc.box(min(ex, ex - sx * 0.5), max(ex, ex - sx * 0.5), yc - 0.45, yc + 0.85, zf, zf + t, BLACK, layer=1)
    elif face == "happy":        # > <
        u = 0.62
        cells = [(0, 2), (1, 1), (2, 0), (1, -1), (0, -2)]
        for sx in (-1, 1):
            xc = sx * 2.9
            for cx_, cy_ in cells:
                px = (cx_ - 1) * u if sx < 0 else -(cx_ - 1) * u
                sc.box(xc + px - u / 2, xc + px + u / 2, yc + cy_ * u - u / 2, yc + cy_ * u + u / 2, zf, zf + t, BLACK, layer=1)
    elif face == "cool":         # okulary
        y0, y1 = yc - 0.9, yc + 1.0
        for sx in (-1, 1):
            x0, x1 = (0.9, 4.5) if sx > 0 else (-4.5, -0.9)
            sc.box(x0, x1, y0, y1, zf, zf + t + 0.05, BLACK, layer=1)
        sc.box(-1.0, 1.0, y1 - 0.5, y1, zf, zf + t + 0.05, BLACK, layer=1)
        sc.box(-4.7, 4.7, y1 - 0.35, y1 + 0.35, zf, zf + t + 0.05, BLACK, layer=1)
        for sx in (-1, 1):         # piksele odblasku
            bx = sx * 2.7
            for dx, dy in ((-0.9, 0.15), (-0.45, 0.45), (0.0, 0.15), (-0.45, -0.3), (0.45, -0.3)):
                sc.box(bx + dx - 0.2, bx + dx + 0.2, yc + dy - 0.2 + 0.05, yc + dy + 0.2 + 0.05, zf + t + 0.05, zf + t + 0.09, WHITE, shade=False, layer=2)


def rounded(sc, x0, x1, y0, y1, z0, z1, layer, color=ORANGE, r=None, ex=(), ey=(), paint=None):
    """Prostopadloscian z zaokraglonymi krawedziami; paint(x, y, przod) = kolor miejsca, ex/ey = linie podzialu."""
    lo, hi = (x0, y0, z0), (x1, y1, z1)
    r = r or 0.34 * min(b - a for a, b in zip(lo, hi))
    def lines(a, b, extra=()):
        c = [a + r * k for k in (0, 0.12, 0.3, 0.55, 1)] + [b - r * k for k in (1, 0.55, 0.3, 0.12, 0)]
        return sorted(set(round(v, 4) for v in c + [e for e in extra if a < e < b]))
    G = (lines(x0, x1, ex), lines(y0, y1, ey), lines(z0, z1))
    def rnd(q):
        c = [min(max(v, a + r), b - r) for v, a, b in zip(q, lo, hi)]
        d = [v - w for v, w in zip(q, c)]
        L = math.sqrt(sum(v * v for v in d)) or 1
        return tuple(w + v / L * r for w, v in zip(c, d))
    for ax, sign in ((0, -1), (0, 1), (1, 1), (2, 1)):   # boki, gora, przod (dol i tyl niewidoczne)
        u, v = [i for i in range(3) if i != ax]
        for a, b in zip(G[u], G[u][1:]):
            for c, d in zip(G[v], G[v][1:]):
                def P(s, t):
                    q = [0, 0, 0]
                    q[ax], q[u], q[v] = (hi if sign > 0 else lo)[ax], s, t
                    return q
                Q = [rnd(P(a, c)), rnd(P(b, c)), rnd(P(b, d)), rnd(P(a, d))]
                if (ax == 1) == (sign > 0):
                    Q = Q[::-1]
                m = P((a + b) / 2, (c + d) / 2)
                smooth(sc, Q, paint(m[0], m[1], ax == 2) if paint else color, layer, gloss=0.06)


def body(sc, yb, bh, bob, armL, armR, legs, legz=(0, 0)):
    """Majster: glowa, pod nia tulow w kamizelce, dwie nogi w butach. armL/armR None = reka rysowana osobno."""
    PANTS, BOOT, SHIRT = (52, 74, 116), (96, 62, 40), (52, 74, 116)
    for sx, lg, lz in zip((-1, 1), legs, legz):
        y = max(0, bob) + lg
        rounded(sc, sx * 2.2 - 1.15, sx * 2.2 + 1.15, y + 0.7, yb - 0.3, -1.3 + lz, 1.3 + lz, -0.4, PANTS)
        rounded(sc, sx * 2.2 - 1.4, sx * 2.2 + 1.4, y, y + 1.35, -1.5 + lz, 2.5 + lz, -0.3, BOOT, r=0.5)
    t0, t1 = yb - 1.0, yb + 2.0                          # tulow
    def paint(x, y, front):
        h, x = (y - t0) / (t1 - t0), abs(x)
        if front and h > 0.5 and x < 0.35 + (h - 0.5) * 3.6:
            return SHIRT                                 # dekolt w serek
        if front and x < 0.14:
            return (90, 100, 60)                         # zamek
        if 0.24 < h < 0.44 or (front and 2.6 < x < 3.3 and h > 0.44):
            return STRIPE
        return VEST
    ey = [t0 + (t1 - t0) * k / 20 for k in range(1, 20)] + [t0 + (t1 - t0) * k for k in (0.24, 0.44)]
    ex = [-3.3, -2.6, -0.14, 0.14, 2.6, 3.3] + [k * 0.18 for k in range(-12, 13)]
    rounded(sc, -4.7, 4.7, t0, t1, -2.3, 2.45, -0.2, r=0.8, ex=ex, ey=ey, paint=paint)
    for sx, arm in ((-1, armL), (1, armR)):
        if arm is None:
            continue
        k = max(0.0, min(1.0, arm / 1.6))                # nisko: przy tulowiu, wysoko: obok glowy
        x, y = sx * (5.3 + 1.1 * k), yb - 0.75 + arm * 1.25
        rounded(sc, x - 0.95, x + 0.95, y, y + 2.7, -1.2, 1.2, 0)
    rounded(sc, -BW / 2, BW / 2, yb + 1.5, yb + bh, -BD / 2, BD / 2, 0, r=1.25)


def smooth(sc, pts, color, layer, gloss=0.22):
    """Gladka scianka (bez konturu), cieniowana wg normalnej; tylne scianki pomija."""
    q = [rot(p, sc.yaw, sc.roll) for p in pts]
    u = [q[2][i] - q[0][i] for i in range(3)]
    v = [q[3][i] - q[1][i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    L = math.sqrt(sum(c * c for c in n))
    if L < 1e-9 or n[2] / L <= 0.0:
        return
    lam = max(0.0, sum(n[i] * LIGHT[i] for i in range(3)) / L)
    f = 0.60 + 0.42 * lam + gloss * lam ** 24                                                  # swiatlo + polysk
    k = 1 - min(1.0, f)
    col = tuple(min(255, int(c * f + t * k * 0.25)) for c, t in zip(color, (120, 140, 190)))   # chlodny cien
    sc.faces.append((layer * 1000 + sum(p[2] for p in q) / 4, q, col, False))


def helmet(sc, top, bw):
    """Gladki kask budowlany (top = wierzch korpusu, bw = szerokosc korpusu)."""
    def ring(rx, rz, t, n=4.0, peak=0.0):
        c, s = math.cos(t), math.sin(t)
        x = rx * math.copysign(abs(c) ** (2 / n), c)
        z = rz * math.copysign(abs(s) ** (2 / n), s)
        return x, z + (peak * (1 - (x / rx) ** 2) if z > 0 else 0)
    NT, NP = 56, 14
    T = [2 * math.pi * i / NT for i in range(NT + 1)]
    rx, rz, ry, y0 = bw / 2 + 0.25, 3.05, 3.3, top + 0.25
    bx, bz, pk = rx + 0.65, rz + 0.55, 2.1
    for i in range(NT):                                                                       # rondo z daszkiem
        a, b = ring(bx, bz, T[i], peak=pk), ring(bx, bz, T[i + 1], peak=pk)
        c, d = ring(rx * 0.9, rz * 0.9, T[i]), ring(rx * 0.9, rz * 0.9, T[i + 1])
        smooth(sc, [(a[0], top - 0.2, a[1]), (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], top - 0.2, b[1])], HELMET, 1.1)
        smooth(sc, [(a[0], y0, a[1]), (c[0], y0 + 0.1, c[1]), (d[0], y0 + 0.1, d[1]), (b[0], y0, b[1])], HELMET, 1.15)
    P = [math.pi / 2 * j / NP for j in range(NP + 1)]
    def dome(t, p):
        r = math.cos(p) ** 0.72
        x, z = ring(rx * r, rz * r, t, n=4.0 - 1.6 * math.sin(p))
        return x, y0 + ry * math.sin(p) ** 0.95, z
    for j in range(NP):
        for i in range(NT):
            smooth(sc, [dome(T[i], P[j]), dome(T[i], P[j + 1]), dome(T[i + 1], P[j + 1]), dome(T[i + 1], P[j])], HELMET, 1.2)
    A = [math.pi * j / 28 for j in range(29)]                                                 # zebra: srodkowe i dwa boczne
    for xc, w, sy, sz in ((-2.5, 0.42, 0.90, 0.97), (2.5, 0.42, 0.90, 0.97), (0, 0.62, 1.0, 1.0)):
        def pt(x, a, h):
            return x, y0 + (ry * sy + h) * math.sin(a) ** 0.95, (rz * sz + h * 0.6) * math.copysign(abs(math.cos(a)) ** 0.72, math.cos(a))
        for j in range(28):
            a, b = A[j], A[j + 1]
            smooth(sc, [pt(xc - w, a, 0.34), pt(xc + w, a, 0.34), pt(xc + w, b, 0.34), pt(xc - w, b, 0.34)], HELMET, 1.3)
            for sx in (-1, 1):
                q = [pt(xc + sx * w, a, 0.34), pt(xc + sx * w, a, -0.2), pt(xc + sx * w, b, -0.2), pt(xc + sx * w, b, 0.34)]
                smooth(sc, q if sx > 0 else q[::-1], tuple(min(255, int(c * 1.03)) for c in HELMET), 1.29)


def mustache(sc, yc):
    """Wasy pod oczami (yc = wysokosc oczu): grube w srodku, konce podkrecone."""
    z, c = BD / 2, (92, 52, 32)
    for sx in (-1, 1):
        def pt(t):                                       # os wasa: t 0..1 od srodka do konca
            return 0.05 + 3.7 * t, yc - 2.35 - 0.55 * math.sin(math.pi * min(1, t * 1.15)) + 1.0 * max(0, t - 0.6) ** 1.1 * 2.2
        def half(t):                                     # polowa grubosci
            return 0.32 + 0.52 * math.sin(math.pi * min(1, 0.42 + 0.58 * t)) * (1 - 0.35 * t)
        N = 16
        for i in range(N):
            (xa, ya), (xb, yb) = pt(i / N), pt((i + 1) / N)
            ha, hb = half(i / N), half((i + 1) / N)
            for j in range(8):
                p, q = math.pi * j / 8, math.pi * (j + 1) / 8
                Q = [(sx * xa, ya + ha * math.cos(p), z + 0.6 * math.sin(p)), (sx * xa, ya + ha * math.cos(q), z + 0.6 * math.sin(q)),
                     (sx * xb, yb + hb * math.cos(q), z + 0.6 * math.sin(q)), (sx * xb, yb + hb * math.cos(p), z + 0.6 * math.sin(p))]
                smooth(sc, Q if sx > 0 else Q[::-1], c, 1.4, gloss=0.25)
        xe, ye = pt(1)
        h = half(1)
        disc = [(sx * (xe + h * math.cos(math.pi * k / 8)), ye + h * math.sin(math.pi * k / 8), z + 0.3) for k in range(16)]
        sc.faces.append((1400 + z, [rot(p, sc.yaw, sc.roll) for p in disc], (80, 45, 28), False))


def figure(face, yaw=YAW0, roll=0.0, bob=0.0, br=0.0, armL=0.0, armR=0.0, legs=(0, 0, 0, 0), legz=(0, 0, 0, 0), sticks=0.0):
    sc = Scene(yaw, roll)
    bh = BH * (1 + br)
    yb0, yb1 = LEG_H + bob, LEG_H + bob + bh
    body(sc, yb0, bh, bob, armL, armR, legs[:2], legz[:2])
    ay = yb0 + 2.0
    if sticks:   # drazki trzymane w uniesionych rekach (pod transparent)
        for sx in (-1, 1):
            xc = sx * (BW / 2 + 0.8)
            ys = ay + (armL if sx < 0 else armR)
            sc.box(xc - 0.3, xc + 0.3, ys - 0.8, ys + sticks, -0.3, 0.3, (150, 100, 60))
    eyes(sc, face, yb0 + bh * FACE, bh)
    helmet(sc, yb1, BW)
    mustache(sc, yb0 + bh * FACE)
    return sc.render()


def walk(face, n=6):
    fr = []
    for i in range(n):
        t = 2 * math.pi * i / n
        offs = (0, math.pi, math.pi, 0)
        legs = [max(0, math.sin(t + o)) * 1.5 for o in offs]
        legz = [0.7 * math.cos(t + o) for o in offs]
        fr.append(figure(face, yaw=YAW0 + 5 * math.sin(t), roll=2.2 * math.sin(t), bob=0.3 * abs(math.sin(t)),
                         armL=1.1 * math.sin(t), armR=-1.1 * math.sin(t), legs=legs, legz=legz))
    return fr


def idle(face="sleep", n=4):
    fr = []
    for i in range(n):
        t = 2 * math.pi * i / n
        fr.append(figure(face, yaw=YAW0 + 2 * math.sin(t), br=0.03 * math.sin(t), armL=0.35 * math.sin(t), armR=-0.35 * math.sin(t)))
    return fr


def cheer(n=6):
    fr = []
    for i in range(n):
        t = 2 * math.pi * i / n
        j = max(0, math.sin(t))
        fr.append(figure("cool", yaw=YAW0 + 8 * math.sin(t), roll=3 * math.sin(t), bob=0.9 * j,
                         armL=1.6 * j, armR=1.6 * j, legs=[0.6 * j] * 4))
    return fr


def wave(n=4):
    fr = []
    for i in range(n):
        up = (i % 2 == 0)
        fr.append(figure("wide", yaw=YAW0 - 6, roll=-1.5 if up else 1.5, armR=2.6 if up else 1.2, armL=-0.3,
                         bob=0.25 if up else 0))
    return fr


def banner(n=2):
    fr = []
    for i in range(n):
        up = i % 2
        fr.append(figure("wide", yaw=YAW0 - 4, roll=(-1.0 if up else 1.0), bob=0.3 * up, armL=3.6, armR=3.6, sticks=6.5))
    return fr


def build(outdir):
    sets = {"walk": walk("normal"), "walk_happy": walk("happy"), "sleep": idle("sleep"),
            "cool": cheer(), "wave": wave(), "banner": banner(),
            "error": [figure("happy", yaw=YAW0 - 5), figure("happy", yaw=YAW0 + 6)]}
    names = []
    for k, frames in sets.items():
        row = []
        for i, im in enumerate(frames):
            fn = f"{k}_{i}.png"
            im.save(os.path.join(outdir, fn)); row.append(fn)
        names.append((k, row))
    return names


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    for k, row in build(out):
        print(k, row)
