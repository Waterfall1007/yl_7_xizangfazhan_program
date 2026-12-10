"""Run-length scan of one row or column: prints colour segments with pixel extents.

For UIs made of flat panels, borders and text, a scanline is the cheapest way to
recover geometry without vision: every colour change is a real edge.

Usage:
  python scan.py IMAGE --row 200 [--x0 0 --x1 3096] [--tol 18] [--min-len 6]
  python scan.py IMAGE --col 480 [--y0 0 --y1 1204]
  python scan.py IMAGE --rows 120,360,600 --x0 0 --x1 620      # several rows
  python scan.py IMAGE --edge-h                                     # find long horizontal lines
"""
import argparse
import sys

import numpy as np
from PIL import Image


def hexs(c) -> str:
    return f"#{int(c[0]):02X}{int(c[1]):02X}{int(c[2]):02X}"


def runs(vals: np.ndarray, tol: float, min_len: int):
    """Yield (start, end, mean_colour) for maximal runs within tol of the run's seed colour."""
    out = []
    start = 0
    seed = vals[0].astype(np.float64)
    for i in range(1, len(vals)):
        if np.abs(vals[i] - seed).max() > tol:
            out.append((start, i, vals[start:i].mean(axis=0)))
            start = i
            seed = vals[i].astype(np.float64)
    out.append((start, len(vals), vals[start:len(vals)].mean(axis=0)))
    # merge short runs into the previous one so edge noise does not flood the output
    merged = []
    for s, e, c in out:
        if merged and (e - s) < min_len:
            ps, _, _ = merged[-1]
            merged[-1] = (ps, e, vals[ps:e].mean(axis=0))
        else:
            merged.append((s, e, c))
    return merged


def scan_line(arr, axis, index, lo, hi, tol, min_len):
    line = arr[index, lo:hi] if axis == "row" else arr[lo:hi, index]
    label = "x" if axis == "row" else "y"
    print(f"  {'start':>6} {'end':>6} {'len':>6}  colour")
    for s, e, c in runs(line, tol, min_len):
        print(f"  {lo + s:>6} {lo + e:>6} {e - s:>6}  {hexs(c)}")


def edge_h(arr, min_frac=0.25, tol=25.0):
    """Rows that contain a long horizontal run of near-constant colour -> panel borders."""
    H, W, _ = arr.shape
    prev = None
    for y in range(H):
        row = arr[y]
        best = 1
        run = 1
        for x in range(1, W):
            if np.abs(row[x] - row[x - 1]).max() <= tol:
                run += 1
                best = max(best, run)
            else:
                run = 1
        if best >= W * min_frac:
            if prev is None or y - prev > 4:
                print(f"  y={y:<5d} longest_uniform_run={best}px ({100 * best / W:.0f}% of width)  {hexs(row.mean(axis=0))}")
            prev = y


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--row", type=int)
    ap.add_argument("--rows", type=str)
    ap.add_argument("--col", type=int)
    ap.add_argument("--cols", type=str)
    ap.add_argument("--x0", type=int, default=0)
    ap.add_argument("--x1", type=int, default=None)
    ap.add_argument("--y0", type=int, default=0)
    ap.add_argument("--y1", type=int, default=None)
    ap.add_argument("--tol", type=float, default=18.0)
    ap.add_argument("--min-len", type=int, default=6)
    ap.add_argument("--edge-h", action="store_true")
    ap.add_argument("--min-frac", type=float, default=0.25,
                    help="for --edge-h: minimum share of the width that must be one colour")
    a = ap.parse_args()

    arr = np.asarray(Image.open(a.image).convert("RGB")).astype(np.float64)
    H, W, _ = arr.shape
    x1 = a.x1 or W
    y1 = a.y1 or H
    print(f"image {W}x{H}")

    if a.edge_h:
        print(f"-- long horizontal uniform runs >= {100 * a.min_frac:.0f}% of scanned width (panel edges) --")
        edge_h(arr[a.y0:y1, a.x0:x1], min_frac=a.min_frac)
        return 0

    rows = [a.row] if a.row is not None else ([int(v) for v in a.rows.split(",")] if a.rows else [])
    cols = [a.col] if a.col is not None else ([int(v) for v in a.cols.split(",")] if a.cols else [])

    for y in rows:
        print(f"\n-- row y={y}, x {a.x0}..{x1} --")
        scan_line(arr, "row", y, a.x0, x1, a.tol, a.min_len)
    for x in cols:
        print(f"\n-- col x={x}, y {a.y0}..{y1} --")
        scan_line(arr, "col", x, a.y0, y1, a.tol, a.min_len)
    return 0


if __name__ == "__main__":
    sys.exit(main())
