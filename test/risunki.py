"""Сравнивает картинки двух папок по точкам: python test/risunki.py assets/handy build/risunki"""
import glob
import os
import sys

from PIL import Image

one, two = sys.argv[1:3]
a, b = ({os.path.basename(f) for f in glob.glob(os.path.join(d, "*.png"))} for d in (one, two))
print("файлов:", len(a), len(b), "| только в одной папке:", sorted(a ^ b))
diff = []
for n in sorted(a & b):
    x, y = (Image.open(os.path.join(d, n)).convert("RGBA") for d in (one, two))
    if x.size != y.size or x.tobytes() != y.tobytes():
        diff.append(n)
print("отличаются:", diff)
sys.exit(1 if diff or a ^ b else 0)
