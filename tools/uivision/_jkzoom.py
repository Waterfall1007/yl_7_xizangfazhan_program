# -*- coding: utf-8 -*-
"""Zoom a design-space rect from the design PNG and from the mock side by side (@2x)."""
import sys

from PIL import Image

DESIGN = r'tools\uivision\out\安全集成平台-人员定位@2x.png'
MOCK = r'tools\uivision\out\jk_mock.png'
OUT = r'tools\uivision\out\jk_zoom.png'


def main():
    x0, y0, x1, y1 = (int(v) for v in (sys.argv[1] if len(sys.argv) > 1
                                       else '690,180,830,320').split(','))
    box = (x0 * 2, y0 * 2, x1 * 2, y1 * 2)
    d = Image.open(DESIGN).convert('RGB').crop(box)
    m = Image.open(MOCK).convert('RGB').crop(box)
    side = Image.new('RGB', (d.width * 2 + 16, d.height), (0, 0, 0))
    side.paste(d, (0, 0))
    side.paste(m, (d.width + 16, 0))
    side.save(OUT)
    print('wrote', OUT, side.size)


if __name__ == '__main__':
    main()
