"""Фоны Handy: мир из кубиков и трассировка света на видеокарте (через невидимый Edge).

Координаты: x вправо (0 в центре кадра), y вверх, z вглубь. Камера стоит перед z = 0.
Половина ширины кадра на глубине z: (z + 30) * 0.366; узкая панель показывает около 80% ширины.
"""
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
GX, GY, GZ, CX = 512, 320, 704, 256
HIGH = 2288                                                           # высота картинки; сцена занимает верхние 1536, ниже только пол


def lin(c):
    """'#rrggbb' -> линейный цвет"""
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


class World:
    def __init__(self, seed=1):
        self.v = np.zeros((GZ, GY, GX), np.uint8)
        self.pal = np.zeros((2, 256, 4), np.float32)
        self.ids, self.lights = {}, []
        self.shift = 0                                                # сдвиг по x для группы предметов
        self.rng = np.random.default_rng(seed)

    def mat(self, name, color, emit=0.0, rough=0.7, metal=0.0, lamp=False, floor=False):
        """emit: яркость; lamp: светильник, свет от него считается напрямую (ставить через light)"""
        i = len(self.ids) + 1
        self.ids[name] = i
        self.pal[0, i] = [*lin(color), emit]
        self.pal[1, i] = [rough, metal, float(lamp), float(floor)]

    def box(self, x0, x1, y0, y1, z0, z1, m):
        a = [int(round(k)) for k in (x0 + CX + self.shift, x1 + CX + self.shift, y0, y1, z0, z1)]
        a = [max(0, min(k, lim)) for k, lim in zip(a, (GX, GX, GY, GY, GZ, GZ))]
        self.v[a[4]:a[5], a[2]:a[3], a[0]:a[1]] = self.ids[m] if m else 0
        return a

    def light(self, x0, x1, y0, y1, z0, z1, m):
        """Светящийся кубик, который освещает сцену. Не перекрывать его потом другими."""
        a = self.box(x0, x1, y0, y1, z0, z1, m)
        self.lights.append((a, m))

    def cyl(self, x, y, z, r, length, m, axis="y", r2=None):
        """Цилиндр (конус, если задан r2) из точки (x, y, z) вдоль оси"""
        for i in range(int(length)):
            q = r if r2 is None else r + (r2 - r) * i / max(1, length - 1)
            k = np.arange(-int(q) - 1, int(q) + 2)
            for a in k:
                for b in k[(k * k + a * a) <= q * q + 0.3]:
                    p = {"y": (x + a, y + i, z + b), "x": (x + i, y + a, z + b), "z": (x + a, y + b, z + i)}[axis]
                    self.dot(*p, m)

    def ball(self, x, y, z, r, m, keep=1.0, sy=1.0):
        k = np.arange(-int(r) - 1, int(r) + 2)
        for a in k:
            for b in k:
                for c in k:
                    if a * a + b * b / sy ** 2 + c * c <= r * r + 0.3 and self.rng.random() < keep:
                        self.dot(x + a, y + b, z + c, m)

    def dot(self, x, y, z, m):
        x, y, z = int(round(x)) + CX + self.shift, int(round(y)), int(round(z))
        if 0 <= x < GX and 0 <= y < GY and 0 <= z < GZ:
            self.v[z, y, x] = self.ids[m] if m else 0

    def line(self, a, b, m, w=1):
        a, b = np.array(a, float), np.array(b, float)
        for t in np.linspace(0, 1, int(np.abs(b - a).max() * 1.5) + 2):
            p = np.round(a + (b - a) * t)
            self.box(p[0], p[0] + w, p[1], p[1] + w, p[2], p[2] + w, m)

    def picture(self, x, y, z, w, h, m, draw, k=8):
        """Рисунок в плоскости экрана: draw(d, k) рисует белым на холсте w*k на h*k"""
        im = Image.new("L", (w * k, h * k), 0)
        draw(ImageDraw.Draw(im), k)
        a = np.asarray(im.resize((w, h), Image.BOX)) > 105
        for j, i in zip(*np.nonzero(a)):
            self.dot(x + i, y + h - 1 - j, z, m)

    def render(self, out, look, floor_kind, spp=300, scale=1.0, focal=1400, horizon=614.4, exposure=1.0, bloom=0.10, grade=None):
        size = [int(1024 * scale), int(HIGH * scale)]
        occ = self.v.reshape(GZ // 8, 8, GY // 8, 8, GX // 8, 8).any(axis=(1, 3, 5)).astype(np.uint8)
        rows = []
        if self.lights:
            power = []
            for (x0, x1, y0, y1, z0, z1), m in self.lights:
                e = self.pal[0, self.ids[m]]
                a, b, c = x1 - x0, y1 - y0, z1 - z0
                power.append((a * b + b * c + a * c) ** 0.8 * float(e[:3].max() * e[3]))
            p = np.array(power) / sum(power)
            p = 0.8 * p + 0.2 / len(p)
            cdf = np.cumsum(p)
            A = [[x0, y0, z0, c] for ((x0, x1, y0, y1, z0, z1), m), c in zip(self.lights, cdf)]
            B = [[x1, y1, z1, q] for ((x0, x1, y0, y1, z0, z1), m), q in zip(self.lights, p)]
            E = [[*(self.pal[0, self.ids[m]][:3] * self.pal[0, self.ids[m]][3]), 0] for _, m in self.lights]
            rows = np.array(A + B + E, float).ravel().tolist()
        uni = {"cam": [CX, 37.0, -30.0], "focal": focal * scale, "horizon": horizon / HIGH, "wet": 0.0, "stars": 0.0, **look}
        uni = {k: (lin(v).tolist() if isinstance(v, str) else v) for k, v in uni.items()}
        for k in ("skyTop", "skyMid", "skyLow", "haze"):
            uni[k] = [c * look.get("sky", 1.0) for c in uni[k]]
        uni.pop("sky", None)
        meta = {"grid": [GX, GY, GZ], "size": size, "spp": spp, "floorKind": floor_kind, "palette": self.pal.ravel().tolist(),
                "lights": rows, "uniforms": uni}
        # HANDY_ADD=1: добавить лучи к прошлому рендеру той же сцены, а не начинать заново
        tmp = os.path.join(HERE, "..", "..", "build")
        os.makedirs(tmp, exist_ok=True)
        raw = os.path.join(tmp, os.path.splitext(os.path.basename(out))[0])
        done, old = 0, None
        if os.environ.get("HANDY_ADD"):
            old = np.load(raw + ".npy")
            with open(raw + ".json") as f:
                done = json.load(f)["spp"]
            if old.shape[:2] != (size[1], size[0]):
                raise SystemExit("прошлый рендер другого размера")
        img = run({**meta, "start": done}, self.v.tobytes() + occ.tobytes(), size)
        if old is not None:
            img = (old * done + img * spp) / (done + spp)
        np.save(raw + ".npy", img.astype(np.float32))
        with open(raw + ".json", "w") as f:
            json.dump({"spp": done + spp}, f)
        develop(img, out, exposure, bloom, grade)


def close_edge(prof, p):
    """Закрывает только свой Edge. Он перезапускает сам себя, p.pid уже не тот: свои процессы узнаём по имени временной папки"""
    find = f"Where-Object {{ $_.CommandLine -like '*{os.path.basename(prof)}*' }}"
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    f"Get-CimInstance Win32_Process -Filter \"Name='msedge.exe'\" | {find} | "
                    "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"], capture_output=True)
    p.wait(20)


def run(meta, vox, size):
    """Поднимает страницу на 127.0.0.1, открывает её в невидимом Edge и ждёт картинку"""
    got, ready = {}, threading.Event()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = {"/vox": lambda: vox, "/meta": lambda: json.dumps(meta).encode(),
                    "/": lambda: open(os.path.join(HERE, "render.html"), "rb").read()}.get(self.path)
            self.send_response(200 if body else 404)
            self.send_header("Content-Type", "text/html" if self.path == "/" else "application/octet-stream")
            self.end_headers()
            if body:
                self.wfile.write(body())

        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.end_headers()
            if self.path == "/done":
                got["img"] = data
                ready.set()
            else:
                print(data.decode(errors="replace"), flush=True)
                if data.startswith(b"ERROR"):
                    ready.set()

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix="handy_edge_")
    p = subprocess.Popen([EDGE, "--headless=new", "--no-first-run", "--disable-background-timer-throttling", f"--user-data-dir={prof}",
                          f"http://127.0.0.1:{srv.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ready.wait(3000)
    finally:
        close_edge(prof, p)
        srv.shutdown()
        shutil.rmtree(prof, ignore_errors=True)
    if "img" not in got:
        raise SystemExit("рендер не получился")
    a = np.frombuffer(got["img"], np.float32).reshape(size[1], size[0], 4)[::-1]
    return a[..., :3] / a[..., 3:]


def blur(a, s):
    h, w = a.shape[:2]
    pad = int(s * 3) + 1
    b = np.pad(a, ((pad, pad), (pad, pad), (0, 0)), "edge")
    fy, fx = np.fft.fftfreq(b.shape[0])[:, None], np.fft.rfftfreq(b.shape[1])[None]
    k = np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2))[..., None]
    return np.fft.irfft2(np.fft.rfft2(b, axes=(0, 1)) * k, s=b.shape[:2], axes=(0, 1))[pad:pad + h, pad:pad + w]


def develop(img, out, exposure=1.0, bloom=0.10, grade=None):
    """Проявка: убрать одиночные яркие точки, свечение, тон, виньетка"""
    a = np.maximum(img.astype(np.float64), 0)
    n = np.stack([np.roll(a, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
    top = np.sort(n, axis=0)[-2]
    a = np.minimum(a, top * 1.25 + 0.01)
    a *= exposure
    k = img.shape[1] / 1024
    hot = np.minimum(a, 8)
    glow = sum(w * blur(hot, s * k) for s, w in ((3, 0.40), (10, 0.30), (32, 0.20), (90, 0.10)))
    a = a * (1 - bloom) + glow * bloom * 1.9
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    a *= (1 - 0.30 * np.clip(((x / w - 0.5) / 0.75) ** 2 + ((y / k / 1536 - 0.5) / 0.72) ** 2, 0, 1) ** 1.3)[..., None]
    a = np.clip(a * (2.51 * a + 0.03) / (a * (2.43 * a + 0.59) + 0.14), 0, 1)                   # ACES
    a = np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)
    if grade:
        a = grade(a)
    rng = np.random.default_rng(0)
    a = np.clip(a * 255 + rng.random(a.shape) - 0.5, 0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    im.save(out, quality=94, method=6) if out.endswith(".webp") else im.save(out)
    print(out, os.path.getsize(out) // 1024, "KB", flush=True)
