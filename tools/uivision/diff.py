"""Pixel diff two rendered UI images and report WHERE they differ, numerically.

Purpose: verify a Unity UI against a design mockup without a vision-capable model.
Both images are resampled to the same grid; the report names the differing
regions in pixels and in the mockup's own coordinate space, so each finding maps
straight onto a RectTransform to fix.

Usage:
  python diff.py MOCKUP SCREENSHOT [--cols 32] [--rows 18] [--threshold 12]
                                  [--min-share 2.0] [--out report.md]
"""
import argparse
import sys

import numpy as np
from PIL import Image


def load(path: str, size: tuple[int, int]) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    if im.size != size:
        im = im.resize(size, Image.LANCZOS)
    return np.asarray(im).astype(np.float32)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mockup")
    ap.add_argument("shot")
    ap.add_argument("--cols", type=int, default=32)
    ap.add_argument("--rows", type=int, default=18)
    ap.add_argument("--threshold", type=float, default=12.0,
                    help="per-channel mean abs difference that counts as a change")
    ap.add_argument("--min-share", type=float, default=2.0,
                    help="only report grids where this %% of pixels exceed threshold")
    ap.add_argument("--base", default=None,
                    help="reference size WxH for coordinate mapping (default: mockup size)")
    ap.add_argument("--out", default=None, help="write a markdown summary here")
    a = ap.parse_args()

    m_raw = Image.open(a.mockup).convert("RGB")
    if a.base:
        bw, bh = (int(v) for v in a.base.lower().split("x"))
    else:
        bw, bh = m_raw.size

    ref = load(a.mockup, (bw, bh))
    shot = load(a.shot, (bw, bh))

    d = np.abs(ref - shot)
    per_px = d.mean(axis=2)
    changed = per_px > a.threshold

    print(f"mockup     : {a.mockup}  {m_raw.size[0]}x{m_raw.size[1]}")
    print(f"screenshot : {a.shot}  {Image.open(a.shot).size}")
    print(f"compare at : {bw}x{bh}   threshold={a.threshold}")
    print(f"pixels differing: {100.0 * changed.mean():.2f}%")
    print(f"mean abs diff   : {d.mean():.2f}  (0 = identical)")

    gw, gh = bw // a.cols, bh // a.rows
    print(f"\n-- diff heat map (each cell {gw}x{gh}px) --")
    print("     " + "".join(f"{(c * gw):<5d}" for c in range(0, a.cols, 4)))
    cells = []
    for r in range(a.rows):
        line = ""
        for c in range(a.cols):
            y0, y1 = r * gh, (r + 1) * gh
            x0, x1 = c * gw, (c + 1) * gw
            share = 100.0 * changed[y0:y1, x0:x1].mean()
            cells.append((share, x0, y0, x1, y1))
            line += " " if share < 1 else ("." if share < 5 else ("+" if share < 25 else "#"))
        print(f"{r * gh:4d} {line}")

    print("\n-- regions worth fixing (worst first) --")
    cells.sort(reverse=True)
    shown = 0
    used = []
    for share, x0, y0, x1, y1 in cells:
        if share < a.min_share or shown >= 12:
            break
        # skip cells already covered by a reported, larger region
        if any(x0 >= ux0 and y0 >= uy0 and x1 <= ux1 and y1 <= uy1 for ux0, uy0, ux1, uy1, _ in used):
            continue
        # grow the region over neighbouring hot cells
        gx0, gy0, gx1, gy1 = x0, y0, x1, y1
        for s2, ax0, ay0, ax1, ay1 in cells:
            if s2 < a.min_share:
                continue
            if ax1 >= gx0 - gw and ax0 <= gx1 + gw and ay1 >= gy0 - gh and ay0 <= gy1 + gh:
                gx0, gy0 = min(gx0, ax0), min(gy0, ay0)
                gx1, gy1 = max(gx1, ax1), max(gy1, ay1)
        used.append((gx0, gy0, gx1, gy1, share))
        crop_d = per_px[gy0:gy1, gx0:gx1]
        mc = ref[gy0:gy1, gx0:gx1].reshape(-1, 3).mean(axis=0).astype(int)
        sc = shot[gy0:gy1, gx0:gx1].reshape(-1, 3).mean(axis=0).astype(int)
        print(f"  [{share:5.1f}% diff] x={gx0:<5d} y={gy0:<5d} w={gx1 - gx0:<5d} h={gy1 - gy0:<5d}"
              f"  mockup#{mc[0]:02X}{mc[1]:02X}{mc[2]:02X} vs shot#{sc[0]:02X}{sc[1]:02X}{sc[2]:02X}"
              f"  maxchan={crop_d.max():.0f}")
        shown += 1

    if shown == 0:
        print("  (none above --min-share — renders match closely)")

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(f"# UI diff\n\n- mockup: `{a.mockup}`\n- screenshot: `{a.shot}`\n")
            f.write(f"- differing pixels: {100.0 * changed.mean():.2f}%\n")
            f.write(f"- mean abs diff: {d.mean():.2f}\n")
        print(f"\nwrote {a.out}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
