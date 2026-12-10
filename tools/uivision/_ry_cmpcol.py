# -*- coding: utf-8 -*-
"""Design vs mock, right column only, side by side (half scale)."""
import os
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
DESIGN = os.path.join(OUT, '安全集成平台-人员定位@2x.png')
MOCK = os.path.join(OUT, 'ry_mock.png')
BOX = (2205, 66, 3096, 1200)   # 1x
SCALE = 0.5


def main():
    d = Image.open(DESIGN).convert('RGB')
    m = Image.open(MOCK).convert('RGB')
    x0, y0, x1, y1 = [int(v * 2) for v in BOX]
    a = d.crop((x0, y0, x1, y1))
    b = m.crop((x0, y0, x1, y1))
    w, h = int(a.width * SCALE), int(a.height * SCALE)
    a = a.resize((w, h), Image.LANCZOS)
    b = b.resize((w, h), Image.LANCZOS)
    sheet = Image.new('RGB', (w * 2 + 16, h), (18, 22, 32))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (w + 16, 0))
    out = os.path.join(OUT, 'ry_cmp_col.png')
    sheet.save(out)
    print('wrote', out, sheet.size, '(left design, right mock)')
    return 0


raise SystemExit(main())
