"""Composite two slices on the page background for a visual check.

Usage: python _cmp_slices.py NAME1 NAME2
"""
import os
import sys

from PIL import Image

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
BG = (0, 6, 24, 255)


def comp(name):
    s = Image.open(os.path.join(SLICES, name)).convert("RGBA")
    bg = Image.new("RGBA", s.size, BG)
    bg.alpha_composite(s)
    return bg.convert("RGB")


def main() -> int:
    names = sys.argv[1:]
    imgs = [comp(n) for n in names]
    w = sum(i.width for i in imgs) + 20 * (len(imgs) - 1)
    h = max(i.height for i in imgs)
    out = Image.new("RGB", (w, h), (30, 30, 30))
    x = 0
    for i in imgs:
        out.paste(i, (x, 0))
        x += i.width + 20
    out.save(r"out\_cmp_slices.png")
    print([i.size for i in imgs], "->", r"out\_cmp_slices.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
