"""Image -> structured text report, for models without vision.

Outputs:
  1. basic info (size, aspect, file size)
  2. dominant colour palette with share of pixels
  3. coarse ASCII luminance map (layout skeleton)
  4. optional per-cell colour grid (hex) for precise colour reading
  5. panel/divider detection: long horizontal & vertical runs of near-uniform colour

Usage:
  python analyze.py IMAGE [--cols 100] [--colors] [--edges] [--region x,y,w,h]
"""
import argparse
import sys

import numpy as np
from PIL import Image

RAMP = " .:-=+*#%@"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--cols", type=int, default=100)
    ap.add_argument("--colors", action="store_true", help="print hex colour grid")
    ap.add_argument("--edges", action="store_true", help="detect panel/divider lines")
    ap.add_argument("--region", default=None, help="crop box x,y,w,h before analysis")
    ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()

    im = Image.open(a.image)
    fmt = im.format
    if a.region:
        x, y, w, h = (int(v) for v in a.region.split(","))
        im = im.crop((x, y, x + w, y + h))
    im = im.convert("RGB")
    W, H = im.size

    print(f"== {a.image}")
    print(f"format={fmt} size={W}x{H} aspect={W / H:.3f}")

    arr = np.asarray(im).astype(np.int16)

    # ---- palette -------------------------------------------------------
    small = np.asarray(im.resize((max(1, W // 4), max(1, H // 4)), Image.NEAREST))
    px = small.reshape(-1, 3)
    q = (px // 8) * 8
    uniq, counts = np.unique(q, axis=0, return_counts=True)
    order = np.argsort(-counts)
    total = counts.sum()
    print(f"\n-- palette (top {a.top}, quantised to /8) --")
    for i in order[: a.top]:
        r, g, b = uniq[i]
        share = 100 * counts[i] / total
        lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
        print(f"  #{r:02X}{g:02X}{b:02X}  {share:5.1f}%  lum={lum:5.1f}")

    # ---- ASCII luminance map ------------------------------------------
    cols = a.cols
    rows = max(1, round(cols * H / W * 0.5))  # 0.5 = char cell is ~2x tall
    luma = (0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2])
    cells = np.asarray(Image.fromarray(luma.astype(np.uint8)).resize((cols, rows), Image.BOX))
    print(f"\n-- luminance map ({cols}x{rows} cells, cell={W / cols:.1f}x{H / rows:.1f}px) --")
    print("   " + "".join(str((i // 10) % 10) if i % 10 == 0 else " " for i in range(cols)))
    for r in range(rows):
        line = "".join(RAMP[min(len(RAMP) - 1, int(v) * len(RAMP) // 256)] for v in cells[r])
        print(f"{r:3d}" + line)

    # ---- colour grid of cell means -------------------------------------
    if a.colors:
        rgb = np.asarray(Image.fromarray(arr.astype(np.uint8)).resize((cols, rows), Image.BOX))
        print(f"\n-- cell colour grid ({cols}x{rows}) --")
        for r in range(rows):
            print(f"{r:3d} " + " ".join(f"{rr:02X}{gg:02X}{bb:02X}" for rr, gg, bb in rgb[r]))

    # ---- divider / panel detection -------------------------------------
    if a.edges:
        print("\n-- horizontal divider candidates (row, coverage%, mean hex) --")
        rowstd = arr.reshape(H, -1, 3).std(axis=1).mean(axis=1) if False else None
        flat = arr.reshape(H, W * 3)
        # a divider row is one whose colour barely changes along x
        var = arr.std(axis=1).mean(axis=1)
        prev = None
        for y in range(H):
            if var[y] < 3.0:
                if prev is None or y - prev > 3:
                    mean = arr[y].reshape(-1, 3).mean(axis=0).astype(int)
                    print(f"  y={y:<5d} rowstd={var[y]:.1f}  #{mean[0]:02X}{mean[1]:02X}{mean[2]:02X}")
                prev = y
        print("\n-- vertical divider candidates (col, mean hex) --")
        var2 = arr.std(axis=0).mean(axis=1)
        prev = None
        for x in range(W):
            if var2[x] < 3.0:
                if prev is None or x - prev > 3:
                    mean = arr[:, x].reshape(-1, 3).mean(axis=0).astype(int)
                    print(f"  x={x:<5d} colstd={var2[x]:.1f}  #{mean[0]:02X}{mean[1]:02X}{mean[2]:02X}")
                prev = x

    return 0


if __name__ == "__main__":
    sys.exit(main())
