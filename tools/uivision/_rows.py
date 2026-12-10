# -*- coding: utf-8 -*-
"""Report row bands + ink color in a region. usage: _rows.py PNG x0 y0 x1 y1 [scale]"""
import sys
from PIL import Image
p = sys.argv[1]; x0, y0, x1, y1 = [int(v) for v in sys.argv[2:6]]
sc = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
W, H = im.size
px = im.load()
def bright(c): return max(c) > 90 and (c[0]+c[1]+c[2]) > 150
# row profile
prof = []
for y in range(H):
    n = sum(1 for x in range(W) if bright(px[x, y]))
    prof.append(n)
bands = []
inb = False
for y, n in enumerate(prof):
    if n >= 2 and not inb: st = y; inb = True
    elif n < 2 and inb:
        bands.append((st, y - 1)); inb = False
if inb: bands.append((st, H - 1))
print('bands (y0,y1,h design-px) color:')
for a, b in bands:
    h = (b - a + 1) / sc
    # ink xs
    xs = [x for x in range(W) if any(bright(px[x, y]) for y in range(a, b + 1))]
    cols = {}
    for y in range(a, b + 1):
        for x in range(W):
            if bright(px[x, y]):
                c = px[x, y]
                k = (c[0] // 24 * 24, c[1] // 24 * 24, c[2] // 24 * 24)
                cols[k] = cols.get(k, 0) + 1
    top = max(sorted(cols.items(), key=lambda kv: -kv[1])[:2], key=lambda kv: kv[1])[0]
    print('  y %4d..%4d h=%5.1f  x %4d..%4d w=%5.1f  ink=%s' % (a, b, h, min(xs), max(xs), (max(xs)-min(xs)+1)/sc, top))
