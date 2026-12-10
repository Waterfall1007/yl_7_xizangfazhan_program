"""Dump every <text> element of a design SVG with absolute position and styling.

Figma exports keep text as real `<text>` nodes (with font-family / font-size / fill /
letter-spacing) as long as "Outline text" is NOT checked. Those nodes are the single
most valuable thing in the file: they carry the strings, sizes and colours that a
rasterised mockup can only give you through OCR.

Coordinates: the transform chain is accumulated, so the reported x/y are absolute
canvas pixels. `y` is the SVG *baseline*; `top` shifts it up by an estimated ascent
(0.84 em for CJK-heavy strings, 0.72 em otherwise) so it can be compared with the
top-left boxes produced by `prefab_final.py` / `apply_rect.py`.

Usage:
  python svg_text.py FILE.svg [--region X,Y,W,H] [--grep 文字] [--csv out.csv]
"""
import argparse
import csv
import re
import sys

from lxml import etree

SVG = "{http://www.w3.org/2000/svg}"
CJK = re.compile(r"[\u3000-\u9fff\uff00-\uffef]")


def local(tag):
    return tag.split("}")[-1] if "}" in tag else tag


def style_of(el):
    d = {}
    for k, v in el.attrib.items():
        d[local(k)] = v
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def parse_transform(s):
    m = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]

    def mul(n, o):
        return [
            n[0] * o[0] + n[2] * o[1], n[1] * o[0] + n[3] * o[1],
            n[0] * o[2] + n[2] * o[3], n[1] * o[2] + n[3] * o[3],
            n[0] * o[4] + n[2] * o[5] + n[4], n[1] * o[4] + n[3] * o[5] + n[5],
        ]

    import math
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in re.split(r"[,\s]+", args.strip()) if x]
        if name == "translate":
            t = [1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0]
        elif name == "scale":
            t = [v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0]
        elif name == "rotate":
            a = math.radians(v[0])
            t = [math.cos(a), math.sin(a), -math.sin(a), math.cos(a), 0, 0]
        elif name == "matrix":
            t = v[:6]
        else:
            continue
        m = mul(m, t)
    return m


def apply(m, x, y):
    return (m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5])


def text_of(el):
    """Whole string of a <text>, flattening tspans defensively."""
    parts = []
    for node in el.iter():
        if node is el:
            continue
        if local(node.tag) == "tspan":
            continue
    raw = el.text or ""
    parts.append(raw)
    for ch in el:
        if local(ch.tag) == "tspan":
            parts.append("".join(ch.itertext()))
        else:
            parts.append("".join(ch.itertext()))
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--region", default=None, help="X,Y,W,H keep only text centred inside")
    ap.add_argument("--grep", default=None)
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()

    root = etree.parse(a.svg).getroot()
    rows = []

    def walk(el, m):
        st = dict(style_of(el))
        if el.get("transform"):
            t = parse_transform(el.get("transform"))
            m = [
                m[0] * t[0] + m[2] * t[1], m[1] * t[0] + m[3] * t[1],
                m[0] * t[2] + m[2] * t[3], m[1] * t[2] + m[3] * t[3],
                m[0] * t[4] + m[2] * t[5] + m[4], m[1] * t[4] + m[3] * t[5] + m[5],
            ]
        if local(el.tag) == "text":
            txt = text_of(el)
            if txt:
                x = float(el.get("x", 0) or 0)
                y = float(el.get("y", 0) or 0)
                # a tspan may carry its own x/y
                for ch in el:
                    if local(ch.tag) == "tspan":
                        x = float(ch.get("x", x) or x)
                        y = float(ch.get("y", y) or y)
                        break
                ax, ay = apply(m, x, y)
                fs = st.get("font-size") or ""
                try:
                    fsf = float(str(fs).replace("px", "") or 0)
                except ValueError:
                    fsf = 0.0
                has_cjk = bool(CJK.search(txt))
                asc = 0.84 if has_cjk else 0.72
                rows.append(dict(
                    text=txt, x=round(ax, 1), y=round(ay, 1),
                    top=round(ay - fsf * asc, 1),
                    fs=fs, font=st.get("font-family", ""),
                    weight=st.get("font-weight", ""),
                    fill=st.get("fill", ""), anchor=st.get("text-anchor", "start"),
                    ls=st.get("letter-spacing", ""), id=st.get("id", ""),
                ))
        for ch in el:
            walk(ch, m)

    walk(root, [1, 0, 0, 1, 0, 0])

    if a.region:
        x, y, w, h = (float(v) for v in a.region.split(","))
        rows = [r for r in rows if x <= r["x"] <= x + w and y <= r["y"] <= y + h]
    if a.grep:
        rows = [r for r in rows if a.grep in r["text"]]

    rows.sort(key=lambda r: (r["y"], r["x"]))
    print(f"# {a.svg}: {len(rows)} 段文字")
    print(f"{'x':>8} {'baseline':>9} {'top≈':>7} {'fs':>5} {'fill':>9} {'anchor':>7}  {'font':<18} text")
    for r in rows:
        print(f"{r['x']:>8.1f} {r['y']:>9.1f} {r['top']:>7.1f} {r['fs']:>5} {r['fill']:>9} "
              f"{r['anchor']:>7}  {r['font'][:18]:<18} {r['text']}")

    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)
        print(f"\nwrote {a.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
