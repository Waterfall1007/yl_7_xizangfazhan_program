# -*- coding: utf-8 -*-
"""Sample the design PNG: text colour/darkness in a design-space rect (top-left coords).

Prints the mean of the brightest 5%% of pixels (glyph core colour) plus the darkest
quartile, which is what the eye reads as "text colour vs background".
"""
import sys

from PIL import Image
import numpy as np

DESIGN = r'tools\uivision\out\安全集成平台-人员定位@2x.png'
S = 2


def main():
    rects = sys.argv[1:] or ['496,737,869,762']
    im = np.asarray(Image.open(DESIGN).convert('RGB'), np.int16)
    for r in rects:
        x0, y0, x1, y1 = (int(v) for v in r.split(','))
        crop = im[y0 * S:y1 * S, x0 * S:x1 * S].reshape(-1, 3)
        lum = crop.mean(1)
        hi = crop[lum >= np.percentile(lum, 95)]
        lo = crop[lum <= np.percentile(lum, 25)]
        print('rect %s  glyph=%s  bg=%s' % (
            r, tuple(int(v) for v in hi.mean(0)), tuple(int(v) for v in lo.mean(0))))


if __name__ == '__main__':
    main()
