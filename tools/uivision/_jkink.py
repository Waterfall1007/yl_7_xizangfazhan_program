# -*- coding: utf-8 -*-
"""Measure the ink bbox of text inside a design-space rect of the design PNG.

Ink = pixels brighter than the rect's background by a margin, so antialiased edges
are excluded from the height/width numbers but still visible in the crop.

Usage: python _jkink.py 'x0,y0,x1,y1' ['label']
"""
import sys

from PIL import Image
import numpy as np

DESIGN = r'tools\uivision\out\安全集成平台-人员定位@2x.png'
S = 2


def main():
    im = np.asarray(Image.open(DESIGN).convert('RGB'), np.int16)
    args = sys.argv[1:]
    pairs = [(args[i], args[i + 1] if i + 1 < len(args) and not args[i + 1][0].isdigit() else '')
             for i in range(0, len(args), 2)]
    for rect, label in pairs:
        x0, y0, x1, y1 = (int(v) for v in rect.split(','))
        crop = im[y0 * S:y1 * S, x0 * S:x1 * S]
        lum = crop.mean(2)
        bg = np.percentile(lum, 40)
        mask = lum > bg + 45
        if not mask.any():
            print('%-22s %s  no ink' % (label, rect))
            continue
        ys, xs = np.where(mask)
        print('%-22s %s ink x %.1f..%.1f (w %.1f)  y %.1f..%.1f (h %.1f)' % (
            label, rect,
            x0 + xs.min() / S, x0 + (xs.max() + 1) / S, (xs.max() - xs.min() + 1) / S,
            y0 + ys.min() / S, y0 + (ys.max() + 1) / S, (ys.max() - ys.min() + 1) / S))


if __name__ == '__main__':
    main()
