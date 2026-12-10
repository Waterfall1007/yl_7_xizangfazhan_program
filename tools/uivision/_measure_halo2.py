# -*- coding: utf-8 -*-
"""Measure only the bluish halo glow (exclude white text) in design and render."""
from PIL import Image

D = Image.open(r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png').convert('RGB')
R = Image.open(r'tools\uivision\out\stats_render.png').convert('RGB')


def blue_bounds(img, ox, oy, x0, y0, x1, y1, scale=1, thr=45):
    px = img.load()
    xs, ys = [], []
    for y in range(oy + int(y0 * scale), oy + int(y1 * scale)):
        for x in range(ox + int(x0 * scale), ox + int(x1 * scale)):
            r, g, b = px[x, y]
            if b - r > 25 and b > thr:
                xs.append((x - ox) / scale)
                ys.append((y - oy) / scale)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


b = blue_bounds(D, 59, 1277, 0, 84, 130, 135, scale=2)
print('design halo x %.1f..%.1f w=%.1f | y %.1f..%.1f h=%.1f' % (
    b[0], b[2], b[2] - b[0], b[1], b[3], b[3] - b[1]))
b = blue_bounds(R, 0, 0, 0, 84, 130, 135)
print('render halo x %d..%d w=%d | y %d..%d h=%d' % (
    b[0], b[2], b[2] - b[0], b[1], b[3], b[3] - b[1]))
