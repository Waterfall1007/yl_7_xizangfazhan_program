# -*- coding: utf-8 -*-
"""量用户截图：逐行亮度 + 两条 bar 各自的左右半亮度，判断哪张 tab 底图在显示。"""
from PIL import Image
import numpy as np

SRC = r"C:\Users\63554\.dsh\attachments\v1\objects\3a\3a1136ce2fd2c7726fe9a3a4d90001b5fb91b294f930d53312be356a7754afdd"
im = Image.open(SRC).convert("RGB")
a = np.asarray(im).astype(np.float32)
lum = a.mean(axis=2)
h, w = lum.shape
print("size", w, h)
rows = lum.mean(axis=1)
for y in range(0, h, 4):
    bar = "#" * int(rows[y] / 2)
    print("%3d %5.1f %s" % (y, rows[y], bar[:60]))
