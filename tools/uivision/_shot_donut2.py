# -*- coding: utf-8 -*-
"""Donut vertical extent + centre, crosshair, and derived offsets in design px."""
from PIL import Image

SHOT = r'C:\Users\63554\.dsh\attachments\v1\objects\97\974d2d88e3372c407dab81a90fe35314850e9a5144f3a391d21cd828fc8af3b6'
im = Image.open(SHOT).convert('RGB')
W, H = im.size
px = im.load()


def sat(x, y):
    r, g, b = px[x, y]
    mx, mn = max(r, g, b), min(r, g, b)
    return mx > 120 and (mx - mn) > 80


rows = []
for y in range(0, H):
    c = sum(1 for x in range(19, 143) if sat(x, y))
    rows.append(c)
ys = [y for y, c in enumerate(rows) if c >= 6]
print('donut rows with >=6 saturated px: %d..%d' % (ys[0], ys[-1]))
print('row profile:')
for i in range(0, H, 10):
    print('  y %3d..%3d: %s' % (i, i + 9, ' '.join('%2d' % v for v in rows[i:i + 10])))

xs = [x for x in range(19, 160) if sum(1 for y in range(ys[0], ys[-1] + 1) if sat(x, y)) >= 6]
print('donut cols %d..%d' % (xs[0], xs[-1]))
cx = (xs[0] + xs[-1]) / 2.0
cy = (ys[0] + ys[-1]) / 2.0
rx = (xs[-1] - xs[0]) / 2.0
ry = (ys[-1] - ys[0]) / 2.0
print('donut centre (%.1f,%.1f) radius (%.1f,%.1f)' % (cx, cy, rx, ry))
print('crosshair (98,112) -> offset (%.1f,%.1f) crop px' % (cx - 98, cy - 112))
print('panel width in crop: x 0..258 -> scale %.4f px/design' % (258 / 410.3))
s = 258 / 410.3
print('design: donut radius %.1f px, offset (%.1f,%.1f) px'
      % (rx / s, (cx - 98) / s, (cy - 112) / s))
