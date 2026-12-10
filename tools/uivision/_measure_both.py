# -*- coding: utf-8 -*-
"""Measure halo / hexagon bounds in the design and in the prefab render."""
from PIL import Image

D = Image.open(r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png').convert('RGB')
R = Image.open(r'tools\uivision\out\stats_render.png').convert('RGB')


def bounds2x(img, ox, oy, x0, y0, x1, y1, thr):
    px = img.load()
    xs, ys = [], []
    for y in range(oy + int(y0 * 2), oy + int(y1 * 2)):
        for x in range(ox + int(x0 * 2), ox + int(x1 * 2)):
            r, g, b = px[x, y]
            if max(r, g, b) > thr:
                xs.append((x - ox) / 2)
                ys.append((y - oy) / 2)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def bounds1x(img, x0, y0, x1, y1, thr):
    px = img.load()
    xs, ys = [], []
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            r, g, b = px[x, y]
            if max(r, g, b) > thr:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


OX, OY = 59, 1277  # design module origin at 2x

for name, box in (('halo', (0, 84, 125, 132)), ('hex1', (20, 140, 200, 320))):
    b = bounds2x(D, OX, OY, *box, thr=85)
    if b:
        print('design %-5s x %.1f..%.1f w=%.1f | y %.1f..%.1f h=%.1f' % (
            name, b[0], b[2], b[2] - b[0], b[1], b[3], b[3] - b[1]))

for name, box in (('halo', (0, 84, 125, 132)), ('hex1', (20, 140, 200, 320))):
    b = bounds1x(R, *box, thr=85)
    if b:
        print('render %-5s x %d..%d w=%d | y %d..%d h=%d' % (
            name, b[0], b[2], b[2] - b[0], b[1], b[3], b[3] - b[1]))
