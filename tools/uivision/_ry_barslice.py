# -*- coding: utf-8 -*-
"""Compare barHeader.png against the design's own bar pixels (4x)."""
import os
import sys
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
DESIGN = os.path.join(OUT, '安全集成平台-人员定位@2x.png')
BAR = r'Assets\UI\安全集成平台_slices\barHeader.png'
BOX = (2234.5, 96.4, 407, 41)   # 定位卡状态统计 bar, 1x canvas coords


def main():
    d = Image.open(DESIGN).convert('RGB')
    x, top, w, h = BOX
    ref = d.crop((int(x * 2), int(top * 2), int((x + w) * 2), int((top + h) * 2)))
    bar = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))), BAR)).convert('RGB')
    Z = 3
    ref = ref.resize((ref.width * Z // 2, ref.height * Z // 2), Image.LANCZOS)
    bar = bar.resize((bar.width * Z, bar.height * Z), Image.LANCZOS)
    W = max(ref.width, bar.width)
    H = ref.height + bar.height + 12
    sheet = Image.new('RGB', (W, H), (20, 20, 20))
    sheet.paste(ref, (0, 0))
    sheet.paste(bar, (0, ref.height + 12))
    out = os.path.join(OUT, 'ry_bar_slice.png')
    sheet.save(out)
    print('design crop %dx%d  barHeader %dx%d' % (ref.size + bar.size))
    print('wrote', out, sheet.size)
    return 0


raise SystemExit(main())
