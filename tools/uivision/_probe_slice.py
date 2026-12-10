# -*- coding: utf-8 -*-
"""Probe a sprite slice: size, alpha coverage, and a few sample pixels."""
import sys

from PIL import Image
import numpy as np

for name in sys.argv[1:]:
    im = Image.open(name).convert('RGBA')
    a = np.asarray(im)
    w, h = im.size
    print('%s  %dx%d  alpha_mean=%.1f  opaque=%.1f%%' % (
        name, w, h, a[..., 3].mean(), 100.0 * (a[..., 3] > 10).mean()))
    for p in ((2, 2), (w // 2, h // 2), (w // 2, 6), (w // 2, h - 6)):
        print('   px%s = %s' % (p, tuple(int(v) for v in a[p[1], p[0]])))
