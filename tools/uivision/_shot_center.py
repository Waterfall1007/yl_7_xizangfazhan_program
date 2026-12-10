# -*- coding: utf-8 -*-
"""Analyse the user's screenshot: locate the coloured donut and the crosshair centre."""
import sys

from PIL import Image

p = sys.argv[1]
im = Image.open(p).convert('RGB')
w, h = im.size
px = im.load()
print('size', w, h)

# saturated colours = pie slices (green / blue / purple / teal)
cxs, cys, cn = 0, 0, 0
minx, miny, maxx, maxy = w, h, -1, -1
for y in range(h):
    for x in range(w):
        r, g, b = px[x, y]
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 90 and (mx - mn) > 70:
            cxs += x
            cys += y
            cn += 1
            minx = min(minx, x)
            maxx = max(maxx, x)
            miny = min(miny, y)
            maxy = max(maxy, y)
if cn:
    print('coloured px', cn, 'centroid (%.1f, %.1f)' % (cxs / cn, cys / cn),
          'bbox x %d..%d y %d..%d center (%.1f, %.1f)'
          % (minx, maxx, miny, maxy, (minx + maxx) / 2, (miny + maxy) / 2))

# bright thin lines: count near-white pixels per row/column to find the crosshair
rows = [0] * h
cols = [0] * w
for y in range(h):
    for x in range(w):
        r, g, b = px[x, y]
        if r > 170 and g > 190 and b > 200:
            rows[y] += 1
            cols[x] += 1
best_rows = sorted(range(h), key=lambda y: -rows[y])[:6]
best_cols = sorted(range(w), key=lambda x: -cols[x])[:6]
print('top rows', [(y, rows[y]) for y in sorted(best_rows)])
print('top cols', [(x, cols[x]) for x in sorted(best_cols)])
