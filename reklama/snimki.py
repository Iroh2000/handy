"""Гифка и снимки Handy для описания: снимаются с настоящей панели из build/extension (сначала python sborka.py).

python -X utf8 reklama/snimki.py     → reklama/handy.gif, reklama/working.webp, waiting.webp, done.webp, helpers.webp
"""
import base64
import http.server
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = os.path.join(ROOT, "build", "extension")
sys.path.insert(0, os.path.join(ROOT, "generator", "fony"))
from voxel import EDGE, close_edge                                                          # noqa: E402

CODE = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe")


def film(page, kind, size, scale):
    """Открывает страницу в невидимом Edge и собирает всё, что она пришлёт"""
    got, ready = {}, threading.Event()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/":                                             # панель точного размера внутри окна
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(f'<body style="margin:0"><iframe src="/film?kind={kind}" style="width:{size[0]}px;height:{size[1]}px;border:0"></iframe>'.encode())
                return
            file = page if path == "/film" else os.path.join(EXT, *path.strip("/").split("/"))
            ok = os.path.isfile(file) and ".." not in path
            self.send_response(200 if ok else 404)
            self.send_header("Content-Type", "text/html" if path == "/film" else {"js": "text/javascript", "css": "text/css", "webp": "image/webp"}.get(path.rsplit(".", 1)[-1], "text/plain"))
            self.end_headers()
            if ok:
                with open(file, "rb") as f:
                    self.wfile.write(f.read())

        def do_POST(self):
            got[self.path[1:]] = self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.end_headers()
            if self.path in ("/finish", "/error"):
                ready.set()

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    prof = tempfile.mkdtemp(prefix="handy_edge_")
    p = subprocess.Popen([EDGE, "--headless=new", "--no-first-run", f"--user-data-dir={prof}", f"--window-size={size[0] + 100},{size[1] + 200}",
                          f"--force-device-scale-factor={scale}", f"http://127.0.0.1:{srv.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ready.wait(100)
    finally:
        close_edge(prof, p)
        srv.shutdown()
        shutil.rmtree(prof, ignore_errors=True)
    if "finish" not in got:
        raise SystemExit("съёмка не получилась: " + got.get("error", b"no answer").decode())
    return got


def picture(data):
    return Image.open(io.BytesIO(base64.b64decode(data.split(",", 1)[1]))).convert("RGB")


if __name__ == "__main__":
    if os.path.exists(os.path.join(EXT, "src", "limits.js")):
        raise SystemExit("В build/extension личная сборка. Сначала: python sborka.py")
    page = os.path.join(ROOT, "build", "film.html")
    subprocess.run([CODE, os.path.join(HERE, "stranica.js"), EXT.replace("\\", "/"), page.replace("\\", "/")], check=True, env={**os.environ, "ELECTRON_RUN_AS_NODE": "1"})
    frames = [picture(x) for x in json.loads(film(page, "gif", (320, 480), 1)["frames"])]
    # одна палитра на всю гифку: фон не мерцает, и файл меньше
    probe = Image.new("RGB", (frames[0].width * 6, frames[0].height))
    for i in range(6):
        probe.paste(frames[i * (len(frames) - 1) // 5], (i * frames[0].width, 0))
    man = Image.open(os.path.join(ROOT, "assets", "handy", "walk_0.png")).convert("RGBA").crop((20, 60, 220, 230))      # его цвета важнее фона
    sign = frames[0].crop((20, 125, 100, 190)).resize((240, 195))          # неоновая вывеска
    for i in range(3):
        probe.paste(man, (i * 640, 300), man)
        probe.paste(sign, (i * 640 + 220, 290))
    pal = probe.quantize(255, method=Image.Quantize.MEDIANCUT)
    small = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    gif = os.path.join(HERE, "handy.gif")
    small[0].save(gif, save_all=True, append_images=small[1:], duration=100, loop=0, optimize=False, disposal=1)
    print(gif, len(frames), "кадров", frames[0].size, f"{os.path.getsize(gif) / 1e6:.1f} MB")
    shots = film(page, "stills", (300, 450), 2)
    for name in ("working", "waiting", "done", "helpers"):
        im = picture(shots[name].decode())
        im.save(os.path.join(HERE, name + ".webp"), quality=88, method=6)
        print(name, im.size)
