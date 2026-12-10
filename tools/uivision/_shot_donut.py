# -*- coding: utf-8 -*-
"""Isolate the coloured pie donut (exclude legend swatches) and report its true centre/radius."""
from PIL import Image

SHOT = r'C:\Users\63554\.dsh\attachments\v1\objects\97\974d2d88e3372c407dab81a90fe35314850e9a5144f3a391d21cd828fc8af3b6'
im = Image.open(SHOT).convert('RGB')
W, H = im.size
px = im.load()


def sat(x, y):
    r, g, b = px[x, y]
    mx, mn = max(r, g, b), min(r, g, b)
    return mx > 120 and (mx - mn) > 80


# column histogram of saturated pixels, y 40..196
hist = []
for x in range(0, 200):
    c = sum(1 for y in range(40, 196) if sat(x, y))
    hist.append(c)
print('column saturated counts 0..199:')
for i in range(0, 200, 20):
    print('  x %3d..%3d: %s' % (i, i + 19, ' '.join('%3d' % v for v in hist[i:i + 20])))

# the donut is the wide contiguous band; legend swatches are isolated narrow columns
xs = [x for x, c in enumerate(hist) if c >= 6]
print('columns with >=6 saturated rows:', xs[:3], '...', xs[-3:], 'n=%d' % len(xs))
if xs:
    print('band', xs[0], '..', xs[-1])
