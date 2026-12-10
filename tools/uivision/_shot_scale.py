# -*- coding: utf-8 -*-
"""Find the module frame / header bar span in the user screenshot to fix the px-per-design-unit scale."""
from PIL import Image

SHOT = r'C:\Users\63554\.dsh\attachments\v1\objects\97\974d2d88e3372c407dab81a90fe35314850e9a5144f3a391d21cd828fc8af3b6'
im = Image.open(SHOT).convert('RGB')
W, H = im.size
px = im.load()

for y in (10, 15, 20, 24, 28, 32, 36, 40, 44, 50, 60):
    row = [px[x, y] for x in range(W)]
    lum = [0.3 * r + 0.6 * g + 0.1 * b for r, g, b in row]
    print('y=%3d lum min/max/mean %5.1f %5.1f %5.1f' % (y, min(lum), max(lum), sum(lum) / len(lum)))

print()
print('per-column mean luminance for the frame band y=60..190 (left/right edge search):')
col = []
for x in range(W):
    s = 0.0
    for y in range(60, 190):
        r, g, b = px[x, y]
        s += 0.3 * r + 0.6 * g + 0.1 * b
    col.append(s / 130.0)
print('  first 12:', ' '.join('%.1f' % v for v in col[:12]))
print('  last 12 :', ' '.join('%.1f' % v for v in col[-12:]))
thr = 6.0
xs = [x for x, v in enumerate(col) if v > thr]
print('  columns above %.1f: %d..%d (n=%d)' % (thr, xs[0], xs[-1], len(xs)))

print()
print('header bar span per row (pixels brighter than 55 lum):')
for y in (18, 22, 26, 30, 34, 38):
    xs = [x for x in range(W) if 0.3 * px[x, y][0] + 0.6 * px[x, y][1] + 0.1 * px[x, y][2] > 55]
    if xs:
        print('  y=%2d  %d..%d  n=%d' % (y, xs[0], xs[-1], len(xs)))
