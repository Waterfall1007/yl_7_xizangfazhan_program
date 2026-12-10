# -*- coding: utf-8 -*-
"""Measure the user's screenshot: module width scale, pie (coloured donut) bbox/centre,
decoration crosshair centre, so the pie centre offset can be derived in design px."""
import io

from PIL import Image

SHOT = r'C:\Users\63554\.dsh\attachments\v1\objects\97\974d2d88e3372c407dab81a90fe35314850e9a5144f3a391d21cd828fc8af3b6'

im = Image.open(SHOT).convert('RGB')
W, H = im.size
px = im.load()
print('shot', W, H)

# 1) header bar: bright, blueish, near the top
rows = []
for y in range(0, 60):
    run = 0
    best = 0
    for x in range(W):
        r, g, b = px[x, y]
        if b > 90 and b > r + 25:
            run += 1
            best = max(best, run)
        else:
            run = 0
    rows.append((best, y))
rows.sort(reverse=True)
print('header rows (longest blue run, y):', rows[:6])

# 2) coloured donut: saturated pixels
minx, maxx, miny, maxy = W, -1, H, -1
n = 0
sx = sy = 0.0
for y in range(H):
    for x in range(W):
        r, g, b = px[x, y]
        mx, mn = max(r, g, b), min(r, g, b)
        if mx > 110 and (mx - mn) > 70:
            minx, maxx = min(minx, x), max(maxx, x)
            miny, maxy = min(miny, y), max(maxy, y)
            n += 1
            sx += x
            sy += y
print('donut bbox x %d..%d y %d..%d px %d' % (minx, maxx, miny, maxy, n))
print('donut bbox centre (%.1f,%.1f) centroid (%.1f,%.1f)'
      % ((minx + maxx) / 2.0, (miny + maxy) / 2.0, sx / n, sy / n))
print('donut radius from bbox (%.1f,%.1f)' % ((maxx - minx) / 2.0, (maxy - miny) / 2.0))

# 3) crosshair: longest horizontal / vertical runs of "mid grey" pixels inside the frame
def is_line(p):
    r, g, b = p
    return 60 <= r <= 160 and 60 <= g <= 160 and 60 <= b <= 180 and abs(r - b) < 45


best_h = (0, 0)
for y in range(40, H):
    run = 0
    best = 0
    for x in range(W):
        if is_line(px[x, y]):
            run += 1
            best = max(best, run)
        else:
            run = 0
    if best > best_h[0]:
        best_h = (best, y)
best_v = (0, 0)
for x in range(W):
    run = 0
    best = 0
    for y in range(40, H):
        if is_line(px[x, y]):
            run += 1
            best = max(best, run)
        else:
            run = 0
    if best > best_v[0]:
        best_v = (best, x)
print('crosshair h run %d at y=%d ; v run %d at x=%d' % (best_h[0], best_h[1], best_v[0], best_v[1]))
