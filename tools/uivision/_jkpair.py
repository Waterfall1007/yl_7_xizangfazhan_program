# -*- coding: utf-8 -*-
"""Compose a readable design-vs-mock comparison for the two 检卡 modules.

Reads the full-canvas mock (`out/jk_mock.png`, 2x) and the design PNG, crops both
to a design-space rect, and writes a labelled side-by-side image (design | mock)
plus a magenta-on-design overlay for pixel deltas.

Usage: python _jkpair.py [x0,y0,x1,y1]   (default: both 检卡 modules)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFont, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, 'out', '安全集成平台-人员定位@2x.png')
MOCK = os.path.join(HERE, 'out', 'jk_mock.png')
FONT_DIR = r'C:\Windows\Fonts'


def font(size):
    for name in ('msyh.ttc', 'msyhbd.ttc', 'simhei.ttf'):
        p = os.path.join(FONT_DIR, name)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def main() -> int:
    rect = sys.argv[1] if len(sys.argv) > 1 else '452,96,890,1166'
    x0, y0, x1, y1 = (int(v) for v in rect.split(','))
    box = (x0 * 2, y0 * 2, x1 * 2, y1 * 2)

    design = Image.open(DESIGN).convert('RGB').crop(box)
    mock = Image.open(MOCK).convert('RGB').crop(box)
    w, h = design.size

    pad, gap = 46, 24
    out = Image.new('RGB', (w * 2 + gap + 20, h + pad), (12, 16, 28))
    out.paste(design, (10, pad))
    out.paste(mock, (10 + w + gap, pad))
    draw = ImageDraw.Draw(out)
    small = font(26)
    draw.text((10, 8), 'DESIGN', (120, 200, 255), font=small)
    draw.text((10 + w + gap, 8), 'PREFAB MOCK', (120, 255, 170), font=small)
    path = os.path.join(HERE, 'out', 'jk_pair.png')
    out.save(path)

    d = np.abs(np.asarray(design, np.int16) - np.asarray(mock, np.int16)).sum(2)
    heat = np.asarray(design).copy()
    hot = d > 96
    heat[hot] = (255, 0, 220)
    print('diff mean %.2f  hot %.2f%%' % (d.mean(), 100.0 * hot.mean()))
    Image.fromarray(heat).save(os.path.join(HERE, 'out', 'jk_pair_diff.png'))
    print('wrote', path, out.size)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
