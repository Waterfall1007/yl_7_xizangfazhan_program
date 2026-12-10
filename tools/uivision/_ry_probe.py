# -*- coding: utf-8 -*-
"""Probe the design PNG for module frame edges (body panel + title bar).

Usage: python _ry_probe.py [--png path] [--mode vx --x 2400] [--mode hy --y 400]
Prints run-length segments of quantised colour along the scanline.
"""
import argparse
import sys

from PIL import Image

PNG = r'tools\uivision\out\安全集成平台-人员定位@2x.png'
S = 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--png', default=PNG)
    ap.add_argument('--mode', default='vx')
    ap.add_argument('--x', type=float, default=2400)
    ap.add_argument('--y', type=float, default=400)
    ap.add_argument('--x0', type=float, default=2240)
    ap.add_argument('--x1', type=float, default=3100)
    ap.add_argument('--y0', type=float, default=60)
    ap.add_argument('--y1', type=float, default=1180)
    ap.add_argument('--tol', type=int, default=6)
    a = ap.parse_args()
    im = Image.open(a.png).convert('RGB')
    px = im.load()

    if a.mode == 'vx':
        seq = [(y, px[int(a.x * S), int(y * S)]) for y in range(int(a.y0), int(a.y1), 1)]
        axis = 'y'
    else:
        seq = [(x, px[int(x * S), int(a.y * S)]) for x in range(int(a.x0), int(a.x1), 1)]
        axis = 'x'

    runs = []
    cur = None
    start = seq[0][0]
    for pos, c in seq:
        if cur is None:
            cur, start = c, pos
            continue
        if max(abs(c[i] - cur[i]) for i in range(3)) > a.tol:
            runs.append((start, pos - 1, cur))
            cur, start = c, pos
    runs.append((start, seq[-1][0], cur))
    # merge tiny runs
    for s, e, c in runs:
        if e - s >= 1:
            print('%s %6d-%6d len=%4d  #%02X%02X%02X' % (axis, s, e, e - s + 1, c[0], c[1], c[2]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
