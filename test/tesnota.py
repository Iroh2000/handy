"""Готовит страницу для замера тесноты: 24 панели, по 8 трёх видов. Запускает test/tesnota.sh."""
import sys

o = sys.argv[1]
frames = ""
for p, w, h in (("p2", 240, 450), ("p3", 420, 450), ("p4", 240, 735)):
    with open(f"{o}/{p}.html", encoding="utf-8") as f:
        page = f.read()
    assert f'"{p}" + ' in page
    for i in range(8):
        n = f"{p}_{i:02d}"
        with open(f"{o}/{n}.html", "w", encoding="utf-8") as f:
            f.write(page.replace(f'"{p}" + ', f'"{n}" + '))
        frames += f'<iframe src="{n}.html" style="width:{w}px;height:{h}px;border:0"></iframe>'
with open(f"{o}/tesnota.html", "w", encoding="utf-8") as f:
    f.write('<body style="margin:0"><pre id="log" style="font-size:14px;margin:4px"></pre>' + frames
            + '<script>const s={};addEventListener("message",e=>{s[e.data.slice(0,5)]=e.data;'
              'log.textContent=Object.values(s).sort().join("\\n")});</script>')
