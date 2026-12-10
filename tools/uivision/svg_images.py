"""Pull the base64 <image> bitmaps out of a Figma-exported SVG.

Figma sometimes fills a rectangle with a pattern that wraps a flat bitmap (e.g. a row
of ring charts). Those pixels are part of the design and are invisible to `svg_spec`
(which only sees "fill: pattern"), so dumping them lets the art be inspected or OCR'd.

Usage:
  python svg_images.py FILE.svg [--outdir tools/uivision/out]
"""
import argparse
import base64
import os
import re
import sys

RE = re.compile(
    r'<image[^>]*?id="(?P<id>image[^"]+)"[^>]*?'
    r'xlink:href="data:image/(?P<fmt>png|jpeg|jpg);base64,(?P<b64>[^"]+)"',
    re.S,
)
RE_ANY = re.compile(
    r'<image[^>]*?xlink:href="data:image/(?P<fmt>png|jpeg|jpg);base64,(?P<b64>[^"]+)"',
    re.S,
)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--outdir", default="tools/uivision/out")
    a = ap.parse_args()

    s = open(a.svg, encoding="utf-8").read()
    os.makedirs(a.outdir, exist_ok=True)
    hits = list(RE.finditer(s))
    if not hits:
        hits = list(RE_ANY.finditer(s))
    for i, m in enumerate(hits):
        iid = m.groupdict().get("id") or f"unnamed{i}"
        data = base64.b64decode(m.group("b64"))
        ext = "png" if m.group("fmt").startswith("png") else "jpg"
        out = os.path.join(a.outdir, f"_svg_{iid}.{ext}")
        with open(out, "wb") as f:
            f.write(data)
        size = "?"
        try:
            from PIL import Image
            with Image.open(out) as im:
                size = f"{im.size[0]}x{im.size[1]}"
        except Exception as e:  # noqa: BLE001
            size = f"(unreadable: {e})"
        print(f"{iid:24s} {len(data):8d} bytes  {size}  -> {out}")
    print(f"\n{len(hits)} 个内嵌位图")
    return 0


if __name__ == "__main__":
    sys.exit(main())
