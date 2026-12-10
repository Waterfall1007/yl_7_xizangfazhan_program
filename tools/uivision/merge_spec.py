"""Merge an SVG export (exact geometry + style) with OCR text into one spec sheet.

SVG survives Figma export with exact panel rects, fills, strokes and gradients, but
loses text (converted to outlines). OCR gives text content and rough boxes. Together
they cover each other's blind spot.
"""
import argparse
import json
import re
import sys

sys.path.insert(0, "tools/uivision")

from lxml import etree
from svg_paths import bbox

DEFAULT_SVG = "tools/uivision/out/首页.svg"
DEFAULT_OCR_PATH = "tools/uivision/out/首页.ocr.merged.json"
DEFAULT_OUT = "tools/uivision/out/首页.规格-合并.md"


def L(t):
    return t.split("}")[-1] if "}" in t else t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--svg", default=DEFAULT_SVG)
    ap.add_argument("--ocr", default=DEFAULT_OCR_PATH)
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()
    SVG_PATH = args.svg
    root = etree.parse(SVG_PATH).getroot()

    grads = {}
    for el in root.iter():
        if L(el.tag) in ("linearGradient", "radialGradient"):
            stops = [f"{s.get('stop-color')}@{s.get('stop-opacity', '1')}"
                     for s in el if L(s.tag) == "stop"]
            grads[el.get("id")] = f"{'linear' if 'linear' in L(el.tag) else 'radial'}: " + " → ".join(stops)

    def res(v):
        if not v:
            return ""
        if v.startswith("url(#"):
            return grads.get(v[5:-1], v[5:-1])
        return v

    panels, styled = [], []
    for el in root.iter():
        tag = L(el.tag)
        if tag == "path":
            d = el.get("d") or ""
            bb = bbox(d)
            if not bb:
                continue
            x, y, w, h = (round(v, 1) for v in bb)
            fill, stroke = el.get("fill", ""), el.get("stroke", "")
            sw = el.get("stroke-width", "")
            closed = re.search(r"[Zz]\s*$", d.strip()) is not None
            if w >= 150 and h >= 40 and len(re.findall(r"[A-Za-z]", d)) < 30:
                kind = "斜切装饰" if any(c in d for c in "HhLl") and not closed else "面板"
                if not closed:
                    kind = "切角描边线"
                panels.append(dict(x=x, y=y, w=w, h=h, fill=res(fill), stroke=res(stroke),
                                   sw=sw, kind=kind, d=d[:90]))
        elif tag == "rect":
            x = float(el.get("x", 0)); y = float(el.get("y", 0))
            w = float(el.get("width", 0)); h = float(el.get("height", 0))
            if w >= 60 and h >= 20:
                styled.append(dict(x=round(x, 1), y=round(y, 1), w=round(w, 1), h=round(h, 1),
                                   rx=el.get("rx", ""), fill=res(el.get("fill", "")),
                                   stroke=res(el.get("stroke", "")), sw=el.get("stroke-width", "")))
    for el in root.iter():
        if L(el.tag) != "path":
            continue
        d = el.get("d") or ""
        bb = bbox(d)
        if not bb:
            continue
        x, y, w, h = bb
        st, sw = el.get("stroke", ""), el.get("stroke-width", "")
        if st and sw and 0.5 <= float(sw) <= 6 and 60 <= w <= 900 and 15 <= h <= 600:
            styled.append(dict(x=round(x, 1), y=round(y, 1), w=round(w, 1), h=round(h, 1),
                               rx="(path)", fill="", stroke=res(st), sw=sw))

    ocr = json.load(open(args.ocr, encoding="utf-8"))["lines"]

    def label(x, y):
        best, bd = "", 1e9
        for ln in ocr:
            cx, cy = ln["x"] + ln["w"] / 2, ln["y"] + ln["h"] / 2
            if x - 20 <= cx <= x + 340 and y - 24 <= cy <= y + 70:
                dd = abs(cy - (y + 20))
                if dd < bd:
                    best, bd = ln["text"].replace(" ", ""), dd
        return best[:18]

    out = []
    out.append("# 首页 完整规格（SVG 精确几何 + OCR 文字）")
    out.append("")
    out.append(f"- 画布 3096 × 1204，1 px = 1 RectTransform 单位")
    out.append(f"- SVG 来源：`{SVG_PATH}`")
    out.append(f"- 文字来源：OCR（SVG 里文字已转曲）")
    out.append("")
    out.append("## 面板（SVG `path`，几何精确）")
    out.append("")
    out.append("| 猜测归属 | x | y | w | h | 类型 | 填充 | 描边 | 线宽 |")
    out.append("|---|---:|---:|---:|---:|---|---|---|---:|")
    for p in sorted(panels, key=lambda r: (r["x"], r["y"])):
        out.append(f"| {label(p['x'], p['y'])} | {p['x']} | {p['y']} | {p['w']} | {p['h']} | "
                   f"{p['kind']} | {p['fill'][:46]} | {p['stroke'][:40]} | {p['sw']} |")
    out.append("")
    out.append("## 圆角与描边（SVG `rect` / 描边 `path`）")
    out.append("")
    out.append("| x | y | w | h | rx | 填充 | 描边 | 线宽 |")
    out.append("|---:|---:|---:|---:|---|---|---|---:|")
    for s in sorted({(r["x"], r["y"]): r for r in styled}.values(), key=lambda r: (r["y"], r["x"])):
        out.append(f"| {s['x']} | {s['y']} | {s['w']} | {s['h']} | {s['rx']} | "
                   f"{s['fill'][:44]} | {s['stroke'][:38]} | {s['sw']} |")
    out.append("")
    out.append("## 文字（OCR，坐标为框左上角）")
    out.append("")
    out.append("| x | y | w | h | 字号≈ | 文字 |")
    out.append("|---:|---:|---:|---:|---:|---|")
    for ln in sorted(ocr, key=lambda r: (r["y"], r["x"])):
        out.append(f"| {round(ln['x'])} | {round(ln['y'])} | {round(ln['w'])} | {round(ln['h'])} | "
                   f"{round(ln['h'] * 0.95)} | {ln['text'].replace(' ', '')} |")

    text = "\n".join(out) + "\n"
    open(args.out, "w", encoding="utf-8").write(text)
    print(f"wrote {args.out}")
    print(f"panels={len(panels)} styled={len(styled)} text={len(ocr)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

