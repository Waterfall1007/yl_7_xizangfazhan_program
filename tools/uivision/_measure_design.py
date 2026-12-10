# -*- coding: utf-8 -*-
"""Measure the design: icon row, hexagon cards, header band (2x design -> 1x coords)."""
import numpy as np
from PIL import Image
from collections import deque

DESIGN = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
img = np.asarray(Image.open(DESIGN).convert('RGB'), dtype=np.int16)
R, G, B = img[:, :, 0], img[:, :, 1], img[:, :, 2]
lum = (R + G + B) / 3.0


def label(mask):
    """simple BFS connected components on a boolean mask"""
    h, w = mask.shape
    seen = np.zeros((h, w), bool)
    comps = []
    for y in range(h):
        xs = np.nonzero(mask[y] & ~seen[y])[0]
        for x in xs:
            if seen[y, x]:
                continue
            q = deque([(y, x)])
            seen[y, x] = True
            pts = []
            while q:
                cy, cx = q.popleft()
                pts.append((cy, cx))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        q.append((ny, nx))
            ys = [p[0] for p in pts]
            xs2 = [p[1] for p in pts]
            comps.append({'n': len(pts), 'x0': min(xs2), 'x1': max(xs2),
                          'y0': min(ys), 'y1': max(ys)})
    return comps


def report(name, mask, minpx=60, top=6):
    comps = [c for c in label(mask) if c['n'] >= minpx]
    comps.sort(key=lambda c: -c['n'])
    print('==', name, len(comps))
    for c in comps[:top]:
        print('   n=%5d  x %4d..%4d  y %4d..%4d   1x centre (%6.1f, %6.1f)  1x size (%d,%d)' % (
            c['n'], c['x0'], c['x1'], c['y0'], c['y1'],
            (c['x0'] + c['x1']) / 4.0, (c['y0'] + c['y1']) / 4.0,
            (c['x1'] - c['x0']) // 2, (c['y1'] - c['y0']) // 2))


# icon row band (2x)
band = np.zeros(R.shape, bool)
band[1380:1560, 0:960] = True

green = band & (G > 130) & (R < 130) & (B < 150) & (G - R > 40) & (G - B > 25)
gray = band & (abs(R - G) < 26) & (abs(G - B) < 26) & (lum > 95) & (lum < 205)
blue = band & (B > 130) & (B - R > 45) & (G < 175)

report('GREEN icon', green)
report('GRAY icon', gray)
report('BLUE icon', blue)

# header band: find bright blue horizontal band near y 1270..1360
band2 = np.zeros(R.shape, bool)
band2[1255:1375, 0:960] = True
hb = band2 & (B > 110) & (B - R > 30)
ys, xs = np.nonzero(hb)
if len(ys):
    print('== header band 2x  y %d..%d  x %d..%d  -> 1x y %.1f..%.1f x %.1f..%.1f' % (
        ys.min(), ys.max(), xs.min(), xs.max(), ys.min() / 2, ys.max() / 2, xs.min() / 2, xs.max() / 2))

# hexagons: olive/green dashed inner hexagons in the card area
card = np.zeros(R.shape, bool)
card[1500:2450, 0:960] = True
olive = card & (G > 90) & (G - B > 45) & (R < 150)
report('OLIVE dashes', olive, minpx=40, top=8)
