# -*- coding: utf-8 -*-
"""Compare where text actually lands: design PNG vs prefab mock.

For each named band (design-space rect) print the ink bbox found in the design
PNG and in the mock canvas, so misalignment shows up as two numbers instead of
an eyeball guess.

Usage: python _jkxy.py 'x0,y0,x1,y1=label' [...]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, 'out', '安全集成平台-人员定位@2x.png')
MOCK = os.path.join(HERE, 'out', 'jk_mock.png')


def ink(arr, rect):
    x0, y0, x1, y1 = rect
    crop = arr[y0 * 2:y1 * 2, x0 * 2:x1 * 2].astype(np.int16)
    lum = crop.mean(2)
    mask = lum > np.percentile(lum, 55) + 40
    if not mask.any():
        return None
    ys, xs = np.where(mask)
    return (x0 + xs.min() / 2.0, x0 + (xs.max() + 1) / 2.0,
            y0 + ys.min() / 2.0, y0 + (ys.max() + 1) / 2.0)


def main() -> int:
    design = np.asarray(Image.open(DESIGN).convert('RGB'))
    mock = np.asarray(Image.open(MOCK).convert('RGB'))
    for arg in sys.argv[1:]:
        rect_s, label = arg.split('=')
        rect = tuple(int(v) for v in rect_s.split(','))
        a, b = ink(design, rect), ink(mock, rect)
        fmt = lambda t: 'none' if not t else 'x %.1f..%.1f  y %.1f..%.1f' % t
        print('%-14s design %-34s mock %s' % (label, fmt(a), fmt(b)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
