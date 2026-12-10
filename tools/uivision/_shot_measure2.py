# -*- coding: utf-8 -*-
"""Refined measurement: coloured donut (pie) and crosshair centre inside the frame."""
from PIL import Image

SHOT = r'C:\Users\63554\.dsh\attachments\v1\objects\97\974d2d88e3372c407dab81a90fe35314850e9a5144f3a391d21cd828fc8af3b6'
im = Image.open(SHOT).convert('RGB')
W, H = im.size
px = im.load()

X0, X1, Y0, Y1 = 8, 215, 45, 195

minx, maxx, miny, maxy = W, -1, H, -1
sx = sy = 0.0
n = 0
for y in range(Y0, Y1):
    for x in range(X0, X1):
        r, g, b = px[x, y]
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 120 and (mx - mn) > 80:
            minx, maxx = min(minx, x), max(maxx, x)
            miny, maxy = min(miny, y), max(maxy, y)
            n += 1
            sx += x
            sy += y
print('donut bbox x %d..%d y %d..%d px %d' % (minx, maxx, miny, maxy, n))
print('bbox centre (%.1f,%.1f)  centroid (%.1f,%.1f)'
      % ((minx + maxx) / 2.0, (miny + maxy) / 2.0, sx / n, sy / n))
print('bbox radius (%.1f,%.1f)' % ((maxx - minx) / 2.0, (maxy - miny) / 2.0))

# per-column and per-row extents of the coloured ring (to spot the gap of the ring)
cols = {}
for y in range(Y0, Y1):
    for x in range(X0, X1):
        r, g, b = px[x, y]
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 120 and (mx - mn) > 80:
            cols.setdefault(x, []).append(y)
xs = sorted(cols)
print('ring x span', xs[0], xs[-1])

# crosshair: mid-grey thin lines
def is_line(p):
    r, g, b = p
    return 70 <= r <= 170 and 70 <= g <= 170 and 70 <= b <= 190 and abs(r - b) < 50


bh = []
for y in range(Y0, Y1):
    run = 0
    best = 0
    for x in range(X0, X1):
        if is_line(px[x, y]):
            run += 1
            best = max(best, run)
        else:
            run = 0
    bh.append((best, y))
bh.sort(reverse=True)
print('h-line candidates', bh[:5])
bv = []
for x in range(X0, X1):
    run = 0
    best = 0
    for y in range(Y0, Y1):
        if is_line(px[x, y]):
            run += 1
            best = max(best, run)
        else:
            run = 0
    bv.append((best, x))
bv.sort(reverse=True)
print('v-line candidates', bv[:5])
