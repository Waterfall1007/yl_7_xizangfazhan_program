"""Turn an OCR json (+ source image) into a reusable UI spec: text, rect, colour, size.

Text colour is estimated as the 90th-percentile-brightness pixel inside each text's
bounding box — for light text on a dark dashboard this lands on the glyph colour
rather than the background.

Usage:
  python spec.py IMAGE OCRJSON [--out spec.md] [--scale 1]
"""
import argparse
import json
import sys

import numpy as np
from PIL import Image


def text_colour(arr, x, y, w, h):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(arr.shape[1], int(x + w)), min(arr.shape[0], int(y + h))
    if x1 <= x0 or y1 <= y0:
        return None, 0
    crop = arr[y0:y1, x0:x1].reshape(-1, 3).astype(np.float64)
    lum = 0.2126 * crop[:, 0] + 0.7152 * crop[:, 1] + 0.0722 * crop[:, 2]
    thr = np.percentile(lum, 90)
    sel = crop[lum >= thr]
    return sel.mean(axis=0), thr


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("ocrjson")
    ap.add_argument("--out", default=None)
    ap.add_argument("--scale", type=float, default=1.0,
                    help="divide pixel coords by this if the OCR ran on an upscaled copy")
    a = ap.parse_args()

    im = Image.open(a.image).convert("RGB")
    arr = np.asarray(im)
    data = json.load(open(a.ocrjson, encoding="utf-8"))
    s = a.scale

    lines = []
    for ln in data["lines"]:
        x, y, w, h = (ln[k] / s for k in ("x", "y", "w", "h"))
        col, lum = text_colour(arr, x, y, w, h)
        lines.append({
            "text": ln["text"].replace(" ", ""),
            "x": round(x), "y": round(y), "w": round(w), "h": round(h),
            "col": "#%02X%02X%02X" % tuple(int(v) for v in col) if col is not None else "-",
            "lum": round(lum, 1) if lum else 0,
        })
    lines.sort(key=lambda r: (r["y"], r["x"]))

    out = []
    out.append(f"# 界面规格：{a.image}")
    out.append("")
    out.append(f"- 画布 {im.size[0]}x{im.size[1]}（1 px = 1 RectTransform 单位）")
    out.append(f"- 文字块 {len(lines)} 个，坐标原点左上，y 向下")
    out.append(f"- 字号 ≈ 框高 × 0.95（中文字面高度）")
    out.append("")
    out.append("| x | y | w | h | 字号≈ | 颜色 | 文字 |")
    out.append("|---:|---:|---:|---:|---:|---|---|")
    for r in lines:
        out.append(f"| {r['x']} | {r['y']} | {r['w']} | {r['h']} | {round(r['h'] * 0.95)} | "
                   f"`{r['col']}` | {r['text']} |")
    text = "\n".join(out) + "\n"

    if a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"wrote {a.out} ({len(lines)} lines)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
