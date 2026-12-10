# -*- coding: utf-8 -*-
"""Report canvas size and content bbox/centroid for the decoration sprites."""
import sys

from PIL import Image

FILES = [
    r'Assets\UI\西藏发展-人员定位_slices\报警类型外圆.png',
    r'Assets\UI\西藏发展-人员定位_slices\报警类型统计底图.png',
]
for p in FILES:
    im = Image.open(p).convert('RGBA')
    w, h = im.size
    px = im.load()
    xs, ys, tot = [], [], 0
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            a = px[x, y][3]
            if a > 20:
                tot += 1
                xs.append(x)
                ys.append(y)
                if x < minx:
                    minx = x
                if x > maxx:
                    maxx = x
                if y < miny:
                    miny = y
                if y > maxy:
                    maxy = y
    print(p.split('\\')[-1], 'canvas', w, 'x', h, 'opaque', tot)
    if tot:
        cx = sum(xs) / tot
        cy = sum(ys) / tot
        print('   bbox x %d..%d y %d..%d  bbox-center (%.1f, %.1f)  canvas-center (%.1f, %.1f)'
              % (minx, maxx, miny, maxy, (minx + maxx) / 2, (miny + maxy) / 2, (w - 1) / 2, (h - 1) / 2))
        print('   centroid (%.1f, %.1f)' % (cx, cy))
