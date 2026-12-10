"""List SVG elements inside a rectangular region, with accurate path bounding boxes.

The design SVG has no text (all outlined) and no useful ids, so "what is inside this
panel" has to be answered geometrically. This tool answers it: give a region and it
returns every rect/path/line/ellipse/image whose bbox is (mostly) inside, sorted by
row, with w/h/rx/fill/stroke — plus a text-line histogram built from clustered
small paths, which is the only available proxy for "how many rows of text, and how
tall are the glyphs".

Usage:
  python svg_region.py FILE.svg X,Y,W,H [--slack 6] [--min 2] [--quiet-paths]
  python svg_region.py FILE.svg --preset panels        # the 资源数字化平台 layout regions
"""
import argparse
import re
import sys

from lxml import etree

from svg_paths import bbox as path_bbox

SVG_NS = "{http://www.w3.org/2000/svg}"


def local(t):
    return t.split("}")[-1] if "}" in t else t


def parse_transform(s):
    """Return a 2x3 affine matrix (a,b,c,d,e,f) for the transform list."""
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


def style_of(el):
    d = {}
    for k, v in el.attrib.items():
        d[local(k)] = v.strip()
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def collect(root):
    """Return list of dicts: kind,x,y,w,h,rx,fill,stroke,sw,op,ncmd,dlen,id."""
    out = []
    grads = {}
    for el in root.iter():
        if local(el.tag) in ("linearGradient", "radialGradient"):
            gid = el.get("id", "?")
            stops = [s.get("stop-color") for s in el if local(s.tag) == "stop"]
            grads[gid] = "grad(" + "/".join(x or "?" for x in stops) + ")"

    def walk(el, m, inherited):
        st = dict(inherited)
        st.update(style_of(el))
        if el.get("transform"):
            t = parse_transform(el.get("transform"))
            m = [
                m[0] * t[0] + m[2] * t[1], m[1] * t[0] + m[3] * t[1],
                m[0] * t[2] + m[2] * t[3], m[1] * t[2] + m[3] * t[3],
                m[0] * t[4] + m[2] * t[5] + m[4], m[1] * t[4] + m[3] * t[5] + m[5],
            ]
        tag = local(el.tag)
        rec = None
        if tag == "rect":
            x = float(el.get("x", 0) or 0); y = float(el.get("y", 0) or 0)
            w = float(el.get("width", 0) or 0); h = float(el.get("height", 0) or 0)
            x1, y1 = apply(m, x, y)
            rec = dict(kind=tag, x=x1, y=y1, w=w * m[0], h=h * m[3],
                       rx=st.get("rx") or st.get("ry"))
        elif tag in ("circle", "ellipse"):
            cx = float(el.get("cx", 0) or 0); cy = float(el.get("cy", 0) or 0)
            rx = float(el.get("rx") or el.get("r") or 0)
            ry = float(el.get("ry") or el.get("r") or 0)
            x1, y1 = apply(m, cx - rx, cy - ry)
            rec = dict(kind="ellipse", x=x1, y=y1, w=2 * rx * m[0], h=2 * ry * m[3], rx=None)
        elif tag == "line":
            x1, y1 = apply(m, float(el.get("x1", 0)), float(el.get("y1", 0)))
            x2, y2 = apply(m, float(el.get("x2", 0)), float(el.get("y2", 0)))
            rec = dict(kind="line", x=min(x1, x2), y=min(y1, y2),
                       w=abs(x2 - x1), h=abs(y2 - y1), rx=None)
        elif tag == "image":
            x = float(el.get("x", 0) or 0); y = float(el.get("y", 0) or 0)
            x1, y1 = apply(m, x, y)
            rec = dict(kind="image", x=x1, y=y1,
                       w=float(el.get("width", 0) or 0) * m[0],
                       h=float(el.get("height", 0) or 0) * m[3], rx=None)
        elif tag == "path":
            bb = path_bbox(el.get("d") or "")
            if bb:
                rec = dict(kind="path", x=bb[0], y=bb[1], w=bb[2], h=bb[3], rx=None,
                           ncmd=len(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", el.get("d") or "")),
                           dlen=len(el.get("d") or ""), d=(el.get("d") or ""))
        if rec is not None:
            fill = st.get("fill") or ""
            stroke = st.get("stroke") or ""
            mm = re.match(r"url\(#([^)]+)\)", fill)
            if mm:
                fill = grads.get(mm.group(1), "grad:?")
            mm = re.match(r"url\(#([^)]+)\)", stroke)
            if mm:
                stroke = grads.get(mm.group(1), "grad:?")
            rec.update(fill=fill, stroke=stroke, sw=st.get("stroke-width"),
                       op=st.get("opacity") or st.get("fill-opacity"),
                       id=st.get("id") or "", name=st.get("name") or "")
            rec.setdefault("ncmd", 0)
            rec.setdefault("dlen", 0)
            out.append(rec)
        for ch in el:
            walk(ch, m, st)

    walk(root, [1, 0, 0, 1, 0, 0], {})
    return out


def inside(rec, region, slack):
    x, y, w, h = region
    cx, cy = rec["x"] + rec["w"] / 2, rec["y"] + rec["h"] / 2
    return (x - slack <= cx <= x + w + slack) and (y - slack <= cy <= y + h + slack)


def rows_from(recs, tol=4.0):
    """Cluster element bboxes into text-ish rows by y."""
    lines = []
    for r in sorted(recs, key=lambda r: (r["y"], r["x"])):
        placed = False
        for L in lines:
            if abs(L["y"] - r["y"]) <= tol and abs(L["h"] - r["h"]) <= tol:
                L["n"] += 1
                L["x0"] = min(L["x0"], r["x"])
                L["x1"] = max(L["x1"], r["x"] + r["w"])
                L["y"] = min(L["y"], r["y"])
                placed = True
                break
        if not placed:
            lines.append(dict(y=r["y"], h=r["h"], x0=r["x"], x1=r["x"] + r["w"], n=1))
    return [L for L in lines if L["n"] >= 2]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("region", nargs="?", help="X,Y,W,H")
    ap.add_argument("--preset", default=None)
    ap.add_argument("--slack", type=float, default=6.0)
    ap.add_argument("--min", type=float, default=2.0, dest="min_size")
    ap.add_argument("--max", type=float, default=1e9, dest="max_size")
    ap.add_argument("--lines", action="store_true", help="also print clustered text rows")
    a = ap.parse_args()

    root = etree.parse(a.svg).getroot()
    recs = collect(root)

    presets = {
        "resource": [
            ("左栏A 103-432", (22, 100, 422, 340)),
            ("左下框 451-690", (450, 108, 240, 545)),
            ("左栏B 438-1170", (22, 438, 422, 732)),
            ("右栏A 100-334", (2656, 100, 422, 236)),
            ("右栏B 340-1155", (2656, 340, 422, 818)),
            ("中央 715-2520", (715, 112, 1805, 1080)),
            ("顶栏 0-3096", (0, 0, 3096, 112)),
        ],
        "home": [
            ("左栏A", (22, 100, 422, 240)),
            ("中央", (715, 112, 1805, 1080)),
        ],
    }
    todo = []
    if a.preset:
        todo = presets[a.preset]
    elif a.region:
        todo = [("region", tuple(float(v) for v in a.region.split(",")))]
    else:
        print("need region or --preset")
        return 1

    for title, region in todo:
        sub = [r for r in recs if inside(r, region, a.slack)
               and a.min_size <= max(r["w"], r["h"]) <= a.max_size]
        sub.sort(key=lambda r: (round(r["y"], 1), r["x"]))
        print(f"\n## {title}  region={tuple(round(v,1) for v in region)}  n={len(sub)}")
        print("| x | y | w | h | kind | cmds | fill | stroke | sw |")
        print("|---:|---:|---:|---:|---|---:|---|---:|---:|")
        for r in sub:
            f = lambda v: "" if v in (None, "") else str(v)[:30]
            print(f"| {r['x']:.1f} | {r['y']:.1f} | {r['w']:.1f} | {r['h']:.1f} | {r['kind']} "
                  f"| {r['ncmd']} | {f(r['fill'])} | {f(r['stroke'])} | {f(r['sw'])} |")
        if a.lines:
            print("\ntext-ish rows (>=2 elements sharing y and height):")
            for L in rows_from([r for r in sub if 3 <= r["h"] <= 40]):
                print(f"  y={L['y']:.1f} h={L['h']:.1f} x={L['x0']:.1f}..{L['x1']:.1f} n={L['n']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
