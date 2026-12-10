"""Read a Figma (or Illustrator) SVG export as a numeric spec.

Fills the gap that OCR and pixel measurement cannot: corner radius, stroke width,
gradients, icon paths, exact font sizes and colours. No network, no vision needed.

Usage:
  python svg_spec.py FILE.svg [--min-size 2] [--no-paths] [--out spec.md]
"""
import argparse
import re
import sys

from lxml import etree

SVG = "{http://www.w3.org/2000/svg}"


def local(tag: str) -> str:
    return tag.split("}")[-1] if "}" in tag else tag


def parse_transform(s: str):
    """Return a 2x3 affine matrix (a,b,c,d,e,f) for the transform list."""
    m = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]

    def mul(n, o):
        return [
            n[0] * o[0] + n[2] * o[1], n[1] * o[0] + n[3] * o[1],
            n[0] * o[2] + n[2] * o[3], n[1] * o[2] + n[3] * o[3],
            n[0] * o[4] + n[2] * o[5] + n[4], n[1] * o[4] + n[3] * o[5] + n[5],
        ]

    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", s or ""):
        v = [float(x) for x in re.split(r"[,\s]+", args.strip()) if x]
        if name == "translate":
            t = [1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0.0]
        elif name == "scale":
            t = [v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0]
        elif name == "rotate":
            import math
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
    """Merge presentation attributes with the style="" shorthand."""
    d = {}
    for k, v in el.attrib.items():
        d[local(k)] = v.strip()
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def colour(v):
    if not v or v in ("none", "transparent"):
        return None
    m = re.match(r"rgba?\(([^)]+)\)", v)
    if m:
        parts = [p.strip() for p in re.split(r"[,\s/]+", m.group(1)) if p.strip()]
        try:
            r, g, b = (int(float(parts[i])) for i in range(3))
            a = float(parts[3]) if len(parts) > 3 else 1.0
            return f"#{r:02X}{g:02X}{b:02X}" + (f"@{a:g}" if a < 1 else "")
        except (ValueError, IndexError):
            return v
    if v.startswith("#"):
        return v.upper()
    return v


def collect(path, min_size, want_paths):
    tree = etree.parse(path)
    root = tree.getroot()
    vb = root.get("viewBox")
    w = root.get("width", "?")
    h = root.get("height", "?")
    print(f"# {path}")
    print(f"size={w}x{h}  viewBox={vb}")
    if vb:
        try:
            vx, vy, vw, vh = (float(v) for v in re.split(r"[,\s]+", vb.strip()))
            print(f"scale: {float(str(w).rstrip('px')) / vw if w not in ('?', None) else 1:.4f}x")
        except (ValueError, ZeroDivisionError, TypeError):
            pass

    rows = []
    gradients = {}

    def walk(el, m, depth, inherited):
        tag = local(el.tag)
        st = dict(inherited)
        st.update(style_of(el))
        m = parse_transform_mul(m, el.get("transform")) if el.get("transform") else m

        fill = colour(st.get("fill"))
        stroke = colour(st.get("stroke"))
        sw = st.get("stroke-width")
        op = st.get("opacity") or st.get("fill-opacity")

        def add(kind, x, y, w_, h_, extra=""):
            if w_ is None or h_ is None:
                if not want_paths:
                    return
            if w_ is not None and h_ is not None and (w_ < min_size or h_ < min_size):
                return
            rows.append({
                "kind": kind, "x": x, "y": y, "w": w_, "h": h_,
                "fill": fill, "stroke": stroke, "sw": sw, "op": op,
                "rx": st.get("rx") or st.get("ry"),
                "id": st.get("id") or st.get("name") or "",
                "extra": extra,
            })

        if tag == "rect":
            x = float(el.get("x", 0)); y = float(el.get("y", 0))
            rw = float(el.get("width", 0)); rh = float(el.get("height", 0))
            x1, y1 = apply(m, x, y)
            add("rect", round(x1, 1), round(y1, 1), round(rw * m[0], 1), round(rh * m[3], 1))
        elif tag in ("circle", "ellipse"):
            cx = float(el.get("cx", 0)); cy = float(el.get("cy", 0))
            rx = float(el.get("rx") or el.get("r", 0))
            ry = float(el.get("ry") or el.get("r", 0))
            x1, y1 = apply(m, cx - rx, cy - ry)
            add("ellipse", round(x1, 1), round(y1, 1), round(2 * rx * m[0], 1), round(2 * ry * m[3], 1))
        elif tag == "line":
            x1, y1 = apply(m, float(el.get("x1", 0)), float(el.get("y1", 0)))
            x2, y2 = apply(m, float(el.get("x2", 0)), float(el.get("y2", 0)))
            add("line", round(min(x1, x2), 1), round(min(y1, y2), 1),
                round(abs(x2 - x1), 1), round(abs(y2 - y1), 1))
        elif tag == "text":
            x, y = apply(m, float(el.get("x", 0)), float(el.get("y", 0)))
            txt = "".join(el.itertext()).strip()
            fs = st.get("font-size", "")
            rows.append({
                "kind": "text", "x": round(x, 1), "y": round(y, 1), "w": None, "h": None,
                "fill": fill, "stroke": None, "sw": None, "op": op, "rx": None,
                "id": st.get("font-family", ""), "extra": f'{fs} "{txt}"',
            })
        elif tag == "image":
            x = float(el.get("x", 0)); y = float(el.get("y", 0))
            rw = float(el.get("width", 0)); rh = float(el.get("height", 0))
            x1, y1 = apply(m, x, y)
            add("image", round(x1, 1), round(y1, 1), round(rw * m[0], 1), round(rh * m[3], 1))
        elif tag == "path" and want_paths:
            d = el.get("d") or ""
            nums = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
            if nums:
                xs = nums[0::2][:200]; ys = nums[1::2][:200]
                if xs and ys:
                    x0, y0 = apply(m, min(xs), min(ys))
                    x1, y1 = apply(m, max(xs), max(ys))
                    add("path", round(x0, 1), round(y0, 1), round(abs(x1 - x0), 1), round(abs(y1 - y0), 1),
                        extra=f"{len(d)} chars" + (f" fill-rule={st.get('fill-rule')}" if st.get("fill-rule") else ""))
        elif tag == "linearGradient" or tag == "radialGradient":
            gid = el.get("id", "?")
            stops = [colour(s.get("stop-color")) or "?" for s in el if local(s.tag) == "stop"]
            gradients[gid] = f"{tag}({el.get('x1', '')},{el.get('y1', '')} -> {el.get('x2', '')},{el.get('y2', '')}) " + " / ".join(stops)

        for ch in el:
            walk(ch, m, depth + 1, st)

    def parse_transform_mul(m, s):
        t = parse_transform(s)
        return [
            m[0] * t[0] + m[2] * t[1], m[1] * t[0] + m[3] * t[1],
            m[0] * t[2] + m[2] * t[3], m[1] * t[2] + m[3] * t[3],
            m[0] * t[4] + m[2] * t[5] + m[4], m[1] * t[4] + m[3] * t[5] + m[5],
        ]

    walk(root, [1, 0, 0, 1, 0, 0], 0, {})

    # resolve url(#id) references against the collected gradients
    for r in rows:
        for key in ("fill", "stroke"):
            v = r[key]
            if isinstance(v, str) and v.startswith("url(#"):
                gid = v[5:].rstrip(")")
                r[key] = f"grad:{gradients.get(gid, gid)}"

    if gradients:
        print("\n## gradients")
        for k, v in gradients.items():
            print(f"  {k}: {v}")

    rows.sort(key=lambda r: (r["y"], r["x"]))
    print(f"\n## elements ({len(rows)})")
    print("| kind | x | y | w | h | rx | fill | stroke | sw | extra |")
    print("|---|---:|---:|---:|---:|---:|---|---|---:|---|")
    for r in rows:
        f = lambda v: "" if v is None else v
        print(f"| {r['kind']} | {f(r['x'])} | {f(r['y'])} | {f(r['w'])} | {f(r['h'])} | "
              f"{f(r['rx'])} | {f(r['fill'])} | {f(r['stroke'])} | {f(r['sw'])} | {f(r['extra'])} |")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--min-size", type=float, default=2.0)
    ap.add_argument("--no-paths", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if a.out:
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            collect(a.svg, a.min_size, not a.no_paths)
        open(a.out, "w", encoding="utf-8").write(buf.getvalue())
        print(f"wrote {a.out} ({len(buf.getvalue().splitlines())} lines)")
    else:
        collect(a.svg, a.min_size, not a.no_paths)
    return 0


if __name__ == "__main__":
    sys.exit(main())
