# -*- coding: utf-8 -*-
"""Measure the halo and hexagon sprite bounds in the design (2x)."""
from PIL import Image

D = Image.open(r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png').convert('RGB')
PX = D.load()


def bounds(x0, y0, x1, y1, thr):
    xs, ys = [], []
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = PX[x, y]
            if max(r, g, b) > thr:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


# module origin at 1x (29.5, 638.5) -> 2x (59, 1277)
OX, OY = 59, 1277
for thr in (70, 90, 110):
    b = bounds(OX + 0, OY + 170, OX + 150, OY + 250, thr)
    if b:
        print('halo1 thr=%d 1x x %.1f..%.1f (w %.1f)  y %.1f..%.1f (h %.1f)' % (
            thr, (b[0] - OX) / 2, (b[2] - OX) / 2, (b[2] - b[0]) / 2,
            (b[1] - OY) / 2, (b[3] - OY) / 2, (b[3] - b[1]) / 2))

for thr in (80, 110, 140):
    b = bounds(OX + 60, OY + 300, OX + 330, OY + 640, thr)
    if b:
        print('hex thr=%d 1x x %.1f..%.1f (w %.1f)  y %.1f..%.1f (h %.1f)' % (
            thr, (b[0] - OX) / 2, (b[2] - OX) / 2, (b[2] - b[0]) / 2,
            (b[1] - OY) / 2, (b[3] - OY) / 2, (b[3] - b[1]) / 2))
