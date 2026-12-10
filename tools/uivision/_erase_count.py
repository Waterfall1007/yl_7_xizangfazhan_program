"""Erase the baked "81" from 接入总数.png so the runtime count can be drawn as Text.

The hexagon slice exported from the design has the number, the "个" suffix and the
"接入总数" label baked in. The number is data driven (shipin_shebeizhuangtaitongji.cs
writes zaixian_.text), so it must not be baked. We erase only the digits: each row of
the number box is filled by interpolating between the pixels just left and right of it,
which is invisible on the smooth hexagon interior.

Usage: python _erase_count.py [--dry-run]
"""
import os
import sys

import numpy as np
from PIL import Image

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
SRC = os.path.join(SLICES, "接入总数.png")
DST = os.path.join(SLICES, "接入总数_无数字.png")

# slice pixel box covering the digits (slice is 1:1 with design px, placed at 45,848.5)
# digits ink: x 56..101, y 55..79; the label "接入总数" starts at y 81.5, so stop at 80.
# The fill mirrors the clean interior band below the label around the seam y=Y1, which
# keeps the vertical gradient continuous at the seam.
X0, X1 = 46, 114          # exclusive right edge
Y0, Y1 = 44, 80


def main() -> int:
    img = Image.open(SRC).convert("RGBA")
    a = np.asarray(img).astype(np.float32)
    for y in range(Y0, Y1):
        a[y, X0:X1] = a[2 * Y1 - y, X0:X1]
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if "--dry-run" in sys.argv:
        out.save(r"out\_hex_nodigits_preview.png")
        print("dry run ->", r"out\_hex_nodigits_preview.png")
        return 0
    out.save(DST)
    print("wrote", DST, out.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
