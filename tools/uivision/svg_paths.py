"""Classify SVG <path> elements by real bounding box, to recover panels/icons/text-runs.

Figma emits a rectangle as <rect> only when all four corner radii agree; otherwise it
becomes a <path>. A design made of per-corner-rounded panels therefore has almost no
<rect> in the export — this recovers the geometry, and flags which paths are frames,
which are icons, and which are outlines of converted text.

Usage:
  python svg_paths.py FILE.svg [--min-frame 120] [--show frames,icons,text]
"""
import argparse
import re
import sys

from lxml import etree

SVG = "http://www.w3.org/2000/svg"
NUM = re.compile(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?")


def local(t):
    return t.split("}")[-1] if "}" in t else t


def bbox(d):
    """Approximate bounding box of a path 'd' (Bezier control points included).

    Correct per-command parameter counts and relative/absolute tracking; control
    points are included so the box is a slight over-estimate, never an under-estimate.
    """
    toks = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?", d)
    xs, ys = [], []
    cx = cy = 0.0
    startx = starty = 0.0
    cmd = None
    args = []
    i = 0

    ARGC = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4,
            "q": 4, "t": 2, "a": 7, "z": 0}

    def take(n):
        nonlocal i
        out = args[i:i + n]
        i += n
        return out

    def emit():
        nonlocal cx, cy, startx, starty, cmd, i, args
        if cmd is None:
            return
        low = cmd.lower()
        rel = cmd.islower()
        i = 0
        first = True
        if low == "z":
            cx, cy = startx, starty
            xs.append(cx); ys.append(cy)
            return
        n = ARGC[low]
        while i + n <= len(args):
            p = take(n)
            if low in ("m", "l", "t"):
                x, y = p[0], p[1]
                if rel:
                    x += cx; y += cy
                if low == "m" and first:
                    startx, starty = x, y
                cx, cy = x, y
                xs.append(cx); ys.append(cy)
            elif low == "h":
                cx = p[0] + (cx if rel else 0.0)
                xs.append(cx)
            elif low == "v":
                cy = p[0] + (cy if rel else 0.0)
                ys.append(cy)
            elif low == "c":
                c1x, c1y, c2x, c2y, ex, ey = p
                if rel:
                    c1x += cx; c1y += cy; c2x += cx; c2y += cy; ex += cx; ey += cy
                xs.extend([c1x, c2x, ex]); ys.extend([c1y, c2y, ey])
                cx, cy = ex, ey
            elif low == "s":
                c2x, c2y, ex, ey = p
                if rel:
                    c2x += cx; c2y += cy; ex += cx; ey += cy
                xs.extend([c2x, ex]); ys.extend([c2y, ey])
                cx, cy = ex, ey
            elif low == "q":
                qx, qy, ex, ey = p
                if rel:
                    qx += cx; qy += cy; ex += cx; ey += cy
                xs.extend([qx, ex]); ys.extend([qy, ey])
                cx, cy = ex, ey
            elif low == "a":
                ex, ey = p[5], p[6]
                if rel:
                    ex += cx; ey += cy
                cx, cy = ex, ey
                xs.append(cx); ys.append(cy)
            first = False
        args = args[i:]

    for t in toks:
        if t and t[0].isalpha():
            if cmd is not None:
                emit()
            cmd = t
            args = []
            i = 0
        else:
            args.append(float(t))
    if cmd is not None:
        emit()

    if not xs or not ys:
        return None
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--min-frame", type=float, default=120.0,
                    help="min width for a path to count as a panel frame")
    ap.add_argument("--show", default="frames,icons,text")
    a = ap.parse_args()

    root = etree.parse(a.svg).getroot()
    want = set(a.show.split(","))

    def style_of(el):
        d = {}
        for k, v in el.attrib.items():
            d[local(k)] = v
        for part in (el.get("style") or "").split(";"):
            if ":" in part:
                k, v = part.split(":", 1)
                d[k.strip()] = v.strip()
        return d

    frames, icons, textruns, other = [], [], [], []
    for el in root.iter():
        if local(el.tag) != "path":
            continue
        d = el.get("d") or ""
        bb = bbox(d)
        if not bb:
            continue
        x, y, w, h = (round(v, 1) for v in bb)
        st = style_of(el)
        fill = st.get("fill", "")
        stroke = st.get("stroke", "")
        sw = st.get("stroke-width", "")
        ncmd = len(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", d))
        rec = dict(x=x, y=y, w=w, h=h, fill=fill, stroke=stroke, sw=sw, ncmd=ncmd, dlen=len(d))
        if w >= a.min_frame and h >= 40:
            frames.append(rec)
        elif w <= 72 and h <= 72:
            icons.append(rec)
        elif 6 <= h <= 60 and w <= 900:
            textruns.append(rec)
        else:
            other.append(rec)

    def dump(name, rows, limit=400):
        if name not in want:
            return
        rows.sort(key=lambda r: (r["y"], r["x"]))
        print(f"\n## {name} ({len(rows)})")
        print("| x | y | w | h | cmds | fill | stroke | sw |")
        print("|---:|---:|---:|---:|---:|---|---|---:|")
        for r in rows[:limit]:
            f = lambda v: str(v)[:38]
            print(f"| {r['x']} | {r['y']} | {r['w']} | {r['h']} | {r['ncmd']} | {f(r['fill'])} | {f(r['stroke'])} | {r['sw']} |")
        if len(rows) > limit:
            print(f"... {len(rows) - limit} more")

    print(f"# {a.svg}")
    print(f"total paths: {len(frames) + len(icons) + len(textruns) + len(other)}")
    print(f"  frames(w>={a.min_frame:g}): {len(frames)}   icons(<={72}px): {len(icons)}   "
          f"text-runs: {len(textruns)}   other: {len(other)}")
    dump("frames", frames)
    dump("icons", icons, 60)
    dump("text", textruns, 80)
    return 0


if __name__ == "__main__":
    sys.exit(main())
