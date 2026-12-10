"""Vectorised template match: find a slice PNG's rect inside the design screenshot.

Coarse pass (÷4) over the whole search window using numpy strided windows, then a
±4 px refinement at @2x. Alpha is honoured, so transparent slice areas do not bias
the score.

Usage:
  python _match_slice.py "接入总数.png" --window 30,830,230,1040
  python _match_slice.py "barHeader.png" --window 0,730,470,800 --coarse 8
"""
import argparse
import os

import numpy as np
from PIL import Image

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
DESIGN = r"out\安全集成平台-视频监控@2x.png"
S = 2


def load(slice_name):
    design = np.asarray(Image.open(DESIGN).convert("RGB"), dtype=np.float32)
    img = Image.open(os.path.join(SLICES, slice_name)).convert("RGBA")
    arr = np.asarray(img, dtype=np.float32)
    return design, arr[..., :3], arr[..., 3:4] / 255.0


def score_map(design, rgb, alpha, step):
    """mean |composite - design| for every offset, vectorised."""
    sh, sw = rgb.shape[:2]
    dh, dw = design.shape[:2]
    # strided view of design windows
    win = np.lib.stride_tricks.sliding_window_view(design, (sh, sw), axis=(0, 1))
    # win: (H-sh+1, W-sw+1, 3, sh, sw)
    rgbT = rgb.transpose(2, 0, 1)[None, None]
    aT = alpha[..., 0][None, None, None]
    comp = rgbT * aT + win * (1 - aT)
    err = np.abs(comp - win).mean(axis=(2, 3, 4))
    if step > 1:
        err = err[::step, ::step]
    return err, win.shape[0], win.shape[1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slice")
    ap.add_argument("--window", required=True, help="x0,y0,x1,y1 in design space")
    ap.add_argument("--coarse", type=int, default=4)
    a = ap.parse_args()

    design, rgb, alpha = load(a.slice)
    dh, dw = design.shape[:2]
    x0, y0, x1, y1 = (int(v) for v in a.window.split(","))
    sub = design[y0 * S:y1 * S, x0 * S:x1 * S]

    err, h, w = score_map(sub, rgb, alpha, a.coarse)
    iy, ix = np.unravel_index(np.argmin(err), err.shape)
    py, px = iy * a.coarse, ix * a.coarse
    best = (float(err[iy, ix]), px, py)

    # refine ±coarse at full resolution
    ry0, rx0 = max(0, py - a.coarse), max(0, px - a.coarse)
    ry1, rx1 = min(h, py + a.coarse + 1), min(w, px + a.coarse + 1)
    sh, sw = rgb.shape[:2]
    for yy in range(ry0, ry1):
        for xx in range(rx0, rx1):
            win = sub[yy:yy + sh, xx:xx + sw]
            comp = rgb * alpha + win * (1 - alpha)
            v = float(np.abs(comp - win).mean())
            if v < best[0]:
                best = (v, xx, yy)

    v, px, py = best
    print(f"{a.slice}  ({sw / S:.1f}x{sh / S:.1f})")
    print(f"  best design rect: ({x0 + px / S:.1f}, {y0 + py / S:.1f})  "
          f"size {sw / S:.1f}x{sh / S:.1f}   residual {v:.2f}")


if __name__ == "__main__":
    main()
