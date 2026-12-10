# -*- coding: utf-8 -*-
"""Locate the crosshair (long thin lines) inside the decoration sprites."""
from PIL import Image

FILES = [
    r'Assets\UI\西藏发展-人员定位_slices\报警类型统计底图.png',
    r'Assets\UI\西藏发展-人员定位_slices\报警类型外圆.png',
]
for p in FILES:
    im = Image.open(p).convert('RGBA')
    w, h = im.size
    px = im.load()
    rows = [0] * h
    cols = [0] * w
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if a > 30:
                rows[y] += 1
                cols[x] += 1
    top_rows = sorted(range(h), key=lambda y: -rows[y])[:5]
    top_cols = sorted(range(w), key=lambda x: -cols[x])[:5]
    print(p.split('\\')[-1], 'canvas', w, 'x', h, 'center', ((w - 1) / 2, (h - 1) / 2))
    print('   densest rows', [(y, rows[y]) for y in sorted(top_rows)])
    print('   densest cols', [(x, cols[x]) for x in sorted(top_cols)])
