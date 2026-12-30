"""Общие детали фонов: дома города, вывески, растения, книги, гирлянды. Первый аргумент w: World."""
import numpy as np

WIN = ["w_warm", "w_warm2", "w_cyan", "w_vio", "w_blue", "w_white"]


def city_mats(w):
    M = w.mat
    M("t1", "#23264a", rough=0.35); M("t2", "#1b1d3c", rough=0.35); M("t3", "#2c2450", rough=0.35); M("glassd", "#101430", rough=0.08)
    # окна города: светят слабо, без прямого расчёта
    M("w_warm", "#ffb45e", 1.5); M("w_warm2", "#ff8f3c", 0.85); M("w_cyan", "#4fd8ff", 1.2); M("w_vio", "#a35cff", 1.2); M("w_blue", "#3f6cff", 0.9); M("w_white", "#cfe4ff", 1.3)
    M("n_pink", "#ff2fae", 4.2); M("n_cyan", "#18e0ff", 3.6); M("n_vio", "#8b3dff", 4.2); M("n_red", "#ff2a2a", 6.0); M("n_amber", "#ff9a1f", 4.5)


def tower(w, x0, x1, z0, h, wall, p=0.4, mix=(3, 3, 2, 2, 3, 1), depth=40, cw=2, ch=3, gx=2, gy=3, base=0):
    R = w.rng
    w.box(x0, x1, base, h, z0, z0 + depth, wall)
    mix = np.array(mix) / sum(mix)
    side = 1 if x1 < 0 else -1                                        # какая боковая стена видна
    for y in range(base + 5, h - 5, ch + gy):
        floor_p = p * R.choice([0.35, 1, 1.5], p=[0.35, 0.45, 0.2])
        tone = R.choice(WIN, p=mix)
        for x in range(x0 + 2, x1 - cw, cw + gx):
            m = (tone if R.random() < 0.55 else R.choice(WIN, p=mix)) if R.random() < floor_p else "glassd"
            w.box(x, x + cw, y, y + ch, z0, z0 + 1, m)
        sx = x1 - 1 if side > 0 else x0
        for z in range(z0 + 3, z0 + depth - 3, cw + gx):
            w.box(sx, sx + 1, y, y + ch, z, z + cw, tone if R.random() < floor_p * 0.8 else "glassd")
    for y in range(base + 32, h, 48):                                 # пояса
        w.box(x0 - 1, x1 + 1, y, y + 2, z0 - 1, z0 + depth, "t2")
    w.box(x0 - 1, x1 + 1, h, h + 2, z0 - 1, z0 + depth + 1, "t2")


def roof(w, x0, x1, z0, h, tall=22):
    c = (x0 + x1) // 2
    w.box(x0 + 4, x0 + 11, h, h + 6, z0 + 4, z0 + 12, "t2")
    w.box(x1 - 10, x1 - 5, h, h + 9, z0 + 5, z0 + 12, "t3")
    for dx, k in ((0, 1.0), (4, 0.55), (-5, 0.4)):
        w.box(c + dx, c + dx + 1, h, h + int(tall * k), z0 + 8, z0 + 9, "dsteel")
        w.box(c + dx, c + dx + 1, h + int(tall * k), h + int(tall * k) + 1, z0 + 8, z0 + 9, "n_red")


def board(w, x, y, z, bw, bh, frame, ink, draw):
    w.box(x - 1, x + bw + 1, y - 1, y + bh + 1, z, z + 2, "black")
    w.picture(x, y, z - 1, bw, bh, frame, lambda d, k: d.rounded_rectangle((k * .2, k * .2, bw * k - k * .4, bh * k - k * .4), 2 * k, outline=255, width=int(k * 1.3)))
    w.picture(x, y, z - 1, bw, bh, ink, draw)


def helmet_face(bw, bh):
    """каска и усы: знак Handy"""
    def f(d, k):
        X, Y = lambda v: v * bw * k, lambda v: v * bh * k
        t = int(k * 1.5)
        d.arc((X(.22), Y(.14), X(.78), Y(.78)), 180, 360, fill=255, width=t)
        d.line((X(.14), Y(.47), X(.86), Y(.47)), fill=255, width=t)
        d.line((X(.5), Y(.14), X(.5), Y(.34)), fill=255, width=t)
        for s in (-1, 1):
            d.polygon([(X(.5), Y(.62)), (X(.5 + s * .15), Y(.58)), (X(.5 + s * .27), Y(.68)), (X(.5 + s * .36), Y(.6)),
                       (X(.5 + s * .31), Y(.8)), (X(.5 + s * .14), Y(.82)), (X(.5), Y(.74))], fill=255)
    return f


def crane_icon(bw, bh):
    def f(d, k):
        X, Y = lambda v: v * bw * k, lambda v: v * bh * k
        t = int(k * 1.3)
        for a, b, c, e in ((.35, .2, .35, .85), (.18, .3, .85, .3), (.35, .2, .85, .3), (.72, .3, .72, .55), (.2, .85, .5, .85)):
            d.line((X(a), Y(b), X(c), Y(e)), fill=255, width=t)
        d.rectangle((X(.63), Y(.55), X(.81), Y(.68)), fill=255)
    return f


def plant(w, x, z, y=1, r=9, tall=16, pot="pot", leaves=("leaf", "leaf2", "leaf3")):
    """Куст в горшке"""
    k = max(3, r * 0.6)
    w.cyl(x, y, z, k * 0.75, int(k * 1.6), pot, r2=k)
    top = y + int(k * 1.6)
    w.cyl(x, top, z, k * 0.8, 1, "soil")
    w.box(x, x + 1, top, top + tall - r, z, z + 1, "dwood")
    for dx, dy, dz, q in ((0, 0, 0, 1), (-0.5, -0.3, -0.2, 0.7), (0.55, -0.2, 0, 0.7), (0.1, 0.5, 0.2, 0.75), (-0.2, 0.1, -0.5, 0.6)):
        for m, keep in zip(leaves, (0.34, 0.26, 0.10)):
            w.ball(x + dx * r, top + tall - r + dy * r, z + dz * r, r * q, m, keep)


def palm(w, x, z, y=1, h=34, pot="pot"):
    """Высокое растение с длинными листьями"""
    w.cyl(x, y, z, 5, 10, pot, r2=6.5); w.cyl(x, y + 10, z, 5, 1, "soil")
    for i in range(13):
        a, reach, up = i * 2.4, 9 + i % 3 * 5, h * (0.55 + 0.45 * ((i * 5) % 13) / 13)
        pts = [(x + np.cos(a) * reach * t ** 1.6, y + 11 + up * (t * 1.25 - 0.35 * t ** 3), z + np.sin(a) * reach * 0.7 * t ** 1.6) for t in np.linspace(0, 1, 9)]
        for n, (p, q) in enumerate(zip(pts, pts[1:])):
            w.line(p, q, "leaf2" if (i + n // 3) % 3 else "leaf", 2 if 2 < n < 7 else 1)


def books(w, x0, x1, y, z, h=9, depth=6, fill=0.9, colors=("bk1", "bk2", "bk3", "bk4", "bk5")):
    """Ряд книг или папок корешками к зрителю"""
    x = x0
    while x < x1 - 1:
        t = int(w.rng.integers(1, 4))
        if w.rng.random() < fill:
            k = int(w.rng.integers(max(3, h - 4), h + 1))
            m = w.rng.choice(colors)
            w.box(x, min(x + t, x1), y, y + k, z, z + depth, m)
            if t > 1:
                w.box(x, min(x + t, x1), y + k - 3, y + k - 2, z - 0, z + 1, "paper")
        x += t


def garland(w, a, b, sag, n, lamp, cord="black"):
    pts = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (b[2] - a[2]) * t) for t in np.linspace(0, 1, 60)]
    for p, q in zip(pts, pts[1:]):
        w.line(p, q, cord)
    for t in np.linspace(0.06, 0.94, n):
        x, y, z = pts[int(t * 59)]
        w.light(x, x + 2, y - 3, y - 1, z, z + 2, lamp)


def frame(w, x, y, z, bw, bh, paint, wood="dwood"):
    """Картина на задней стене: paint(i, j) = материал точки, доли 0..1"""
    w.box(x - 2, x + bw + 2, y - 2, y + bh + 2, z, z + 2, wood)
    for i in range(bw):
        for j in range(bh):
            w.dot(x + i, y + j, z - 1, paint(i / bw, j / bh))
