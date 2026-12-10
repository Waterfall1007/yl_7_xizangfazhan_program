# -*- coding: utf-8 -*-
"""打印 PNG 的 alpha 包围盒与尺寸。用法: _bbox.py <png> [...]"""
import sys
from PIL import Image
import numpy as np

for p in sys.argv[1:]:
    im = Image.open(p).convert("RGBA")
    a = np.array(im)
    al = a[..., 3]
    print("==", p, "size", im.size)
    for th in (8, 200):
        ys, xs = np.where(al > th)
        if len(xs) == 0:
            print("   alpha>%d: 空" % th)
            continue
        print("   alpha>%d bbox x %d..%d y %d..%d  w=%d h=%d"
              % (th, xs.min(), xs.max(), ys.min(), ys.max(),
                 xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
