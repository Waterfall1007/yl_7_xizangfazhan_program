# -*- coding: utf-8 -*-
"""Side-by-side: design icon crop (from @2x) vs candidate slice icons, upscaled."""
import os
import sys
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
DESIGN = os.path.join(OUT, '安全集成平台-人员定位@2x.png')
SL = r'Assets\UI\安全集成平台_slices'

# design icon boxes in 1x canvas coords (x, top, w, h)
BOXES = [
    ('定位卡状态统计', 2226.8, 95.7, 37, 37, '定位卡状态统计.png'),
    ('监控设备状态统计', 2650.7, 95.7, 41, 43, '监控设备数量统计.png'),
    ('报警监测', 2650.7, 441.1, 28, 28, '报警监测.png'),
    ('井下实时概况', 2226.8, 608.3, 29, 29, '井下实时概况.png'),
]
SCALE = 3
CELL = 150


def fit(im, box):
    im = im.copy()
    im.thumbnail((box, box), Image.LANCZOS)
    canvas = Image.new('RGBA', (box, box), (24, 40, 78, 255))
    canvas.paste(im, ((box - im.width) // 2, (box - im.height) // 2), im)
    return canvas


def main():
    d = Image.open(DESIGN).convert('RGBA')
    cell = CELL
    sheet = Image.new('RGBA', (cell * 2, cell * len(BOXES)), (24, 40, 78, 255))
    for row, (name, x, top, w, h, cand) in enumerate(BOXES):
        crop = d.crop((int(x * 2), int(top * 2), int((x + w) * 2), int((top + h) * 2)))
        sheet.paste(fit(crop, cell), (0, row * cell))
        p = os.path.join(SL, cand)
        if os.path.isfile(p):
            sheet.paste(fit(Image.open(p).convert('RGBA'), cell), (cell, row * cell))
        print('%-12s design %dx%d  cand %s' % (name, w, h, cand))
    out = os.path.join(OUT, 'ry_icons_cmp.png')
    sheet.save(out)
    print('wrote', out, sheet.size)
    return 0


raise SystemExit(main())
