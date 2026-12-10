# -*- coding: utf-8 -*-
"""Zoom pairs: design (@2x) vs mock (@2x) for the same 1x box, stacked."""
import os
import sys
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
DESIGN = os.path.join(OUT, '安全集成平台-人员定位@2x.png')
MOCK = os.path.join(OUT, 'ry_mock.png')

# 1x boxes: name, x, top, w, h
BOXES = [
    ('定位卡 bar', 2226, 92, 420, 54),
    ('监控 bar', 2650, 92, 420, 54),
    ('井下 body top', 2228, 645, 420, 120),
]
ZOOM = 2
GAP = 8


def main():
    d = Image.open(DESIGN).convert('RGB')
    m = Image.open(MOCK).convert('RGB')
    tiles = []
    for name, x, top, w, h in BOXES:
        box2 = (int(x * 2), int(top * 2), int((x + w) * 2), int((top + h) * 2))
        a = d.crop(box2).resize((int(w * ZOOM), int(h * ZOOM)), Image.NEAREST)
        b = m.crop(box2).resize((int(w * ZOOM), int(h * ZOOM)), Image.NEAREST)
        tiles.append((name, a, b))
    W = max(t[1].width for t in tiles)
    H = sum(t[1].height + t[2].height + GAP * 3 for t in tiles)
    sheet = Image.new('RGB', (W, H), (20, 20, 20))
    y = 0
    for name, a, b in tiles:
        sheet.paste(a, (0, y))
        y += a.height + GAP
        sheet.paste(b, (0, y))
        y += b.height + GAP
        print(name)
    out = os.path.join(OUT, 'ry_zoom_bar.png')
    sheet.save(out)
    print('wrote', out, sheet.size)
    return 0


raise SystemExit(main())
