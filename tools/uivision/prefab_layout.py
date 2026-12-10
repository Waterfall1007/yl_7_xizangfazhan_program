"""Resolve a Unity prefab's RectTransform hierarchy into absolute canvas-pixel rects.

Then the layout can be compared numerically against a mockup analysed by ocr_words.ps1:
both sides end up as "text string + pixel rect", which is a diff a blind model can compute.

Coordinate convention in the output: origin top-left, y grows downward (image coords),
canvas = reference resolution (default 3096x1204, override with --canvas WxH).

Rect maths (Unity semantics):
    size.x  = (anchorMax.x - anchorMin.x) * parentW + sizeDelta.x
    rect.xMin = parentXmin + anchorMin.x * parentW + pos.x - sizeDelta.x * pivot.x
    rect.xMax = parentXmin + anchorMax.x * parentW + pos.x + sizeDelta.x * (1 - pivot.x)
y is mirrored when converting to image coordinates.

Usage:
  python prefab_layout.py PREFAB [--canvas 3096x1204] [--text-only] [--grep S] [--csv out.csv]
"""
import argparse
import csv
import re
import sys

from prefab_tree import build, parse, root_of


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--canvas", default="3096x1204")
    ap.add_argument("--text-only", action="store_true")
    ap.add_argument("--grep", default=None)
    ap.add_argument("--root", default=None,
                    help="node name to use as the layout root (scenes have many roots)")
    ap.add_argument("--csv", default=None)
    a = ap.parse_args()

    cw, ch = (int(v) for v in a.canvas.lower().split("x"))
    docs, _ = parse(a.prefab)
    gos, trs = build(docs)
    root = root_of(trs)
    if a.root:
        hits = [f for f, t in trs.items()
                if (gos.get(t["go"], {}).get("name") or "") == a.root]
        if not hits:
            hits = [f for f, t in trs.items()
                    if a.root in (gos.get(t["go"], {}).get("name") or "")]
        if not hits:
            print(f"root {a.root!r} not found")
            return 1
        matches = len(hits)
        root = hits[0]
        print(f"# using root {a.root!r} ({matches} match(es) in file)")
    if not root:
        print("no RectTransform found")
        return 1

    rows = []

    def walk(fid, parent_rect, depth):
        t = trs[fid]
        g = gos.get(t["go"], {})
        px, py, pw, ph = parent_rect
        amin = t["amin"] or (0, 0)
        amax = t["amax"] or (0, 0)
        pos = t["pos"] or (0, 0)
        size = t["size"] or (0, 0)
        piv = t["pivot"] or (0.5, 0.5)
        # Unity y is up; keep everything in Unity space until the end.
        # `size` here is m_SizeDelta. Unity's rect maths:
        #     size      = sizeDelta + (anchorMax - anchorMin) * parentSize
        #     offsetMin = anchoredPosition - sizeDelta * pivot
        #     rect.min  = anchorMinPx + offsetMin
        # Using size in place of sizeDelta is only equivalent when the axis is not
        # stretched, so keep the two separate.
        sd = size
        w = (amax[0] - amin[0]) * pw + sd[0]
        h = (amax[1] - amin[1]) * ph + sd[1]
        xmin = px + amin[0] * pw + pos[0] - sd[0] * piv[0]
        # parent_rect is given bottom-up: py is the bottom edge
        ymin = py + amin[1] * ph + pos[1] - sd[1] * piv[1]
        rect = (xmin, ymin, w, h)
        rows.append({
            "depth": depth,
            "name": g.get("name", "?"),
            "active": g.get("active", True),
            "text": t.get("text") or "",
            "fontsize": t.get("fontsize"),
            "color": t.get("color"),
            "sprite": t.get("sprite"),
            "x": round(xmin, 1),
            "y_top": round(ch - (ymin + h), 1),
            "w": round(w, 1),
            "h": round(h, 1),
        })
        for c in t["children"]:
            if c in trs:
                walk(c, rect, depth + 1)

    walk(root, (0, 0, cw, ch), 0)

    def norm(s):
        return re.sub(r"\s+", "", s)

    sel = rows
    if a.text_only:
        sel = [r for r in sel if r["text"].strip()]
    if a.grep:
        sel = [r for r in sel if a.grep in r["name"] or a.grep in r["text"]]

    print(f"# canvas {cw}x{ch}, {len(rows)} nodes, showing {len(sel)} (x,y = top-left, image coords)")
    print(f"{'x':>7} {'y':>6} {'w':>7} {'h':>6} {'fs':>5}  {'text/name'}")
    for r in sel:
        label = r["text"].replace("\n", "\\n") if r["text"].strip() else "<" + r["name"] + ">"
        if not r["active"]:
            label += "  [inactive]"
        if len(label) > 70:
            label = label[:67] + "..."
        fs = f"{r['fontsize']:g}" if r["fontsize"] else ""
        print(f"{r['x']:>7} {r['y_top']:>6} {r['w']:>7} {r['h']:>6} {fs:>5}  {label}")

    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)
        print(f"\nwrote {a.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
