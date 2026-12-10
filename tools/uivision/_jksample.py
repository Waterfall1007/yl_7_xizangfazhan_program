# -*- coding: utf-8 -*-
"""Mean colour of a design-space rect in the design PNG and in the prefab mock.

Usage: python _jksample.py 'x0,y0,x1,y1=label' [...]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(HERE, 'out', '安全集成平台-人员定位@2x.png')
MOCK = os.path.join(HERE, 'out', 'jk_mock.png')


def main() -> int:
    design = np.asarray(Image.open(DESIGN).convert('RGB'))
    mock = np.asarray(Image.open(MOCK).convert('RGB'))
    for arg in sys.argv[1:]:
        rect_s, label = arg.split('=')
        x0, y0, x1, y1 = (int(v) * 2 for v in rect_s.split(','))
        a = design[y0:y1, x0:x1].reshape(-1, 3).mean(0)
        b = mock[y0:y1, x0:x1].reshape(-1, 3).mean(0)
        print('%-12s design %s   mock %s' % (
            label, tuple(int(v) for v in a), tuple(int(v) for v in b)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
