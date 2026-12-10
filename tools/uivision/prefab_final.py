"""Layout of a Unity prefab *as it ends up on screen after the slide-in tween*.

Why this exists: the side columns of the 首页 / 资源数字化平台 panels are authored
off-canvas. `PanelBase.Show()` plays two DOTweenAnimation components
(`tweenAnimation_left/right`), which move `transform.localPosition` to `endValueV3`.
So the authored anchoredPosition is only the *start* of an animation, and comparing
it to the design directly is wrong by however far the panel travels.

This tool reads each `DOTweenAnimation` MonoBehaviour, converts `endValueV3`
(a localPosition) back into an anchoredPosition, and then resolves the whole tree
to absolute canvas pixels exactly like `prefab_layout.py`.

Conversions (Ugui RectTransform, axis-agnostic):
    size        = sizeDelta + (anchorMax - anchorMin) * parentSize
    rect.min    = anchorMinPx + anchoredPosition - sizeDelta * pivot
    localPos    = rect.min + size * pivot - parentPivotPx     (pivot position)

Usage:
  python prefab_final.py PREFAB [--csv out.csv] [--grep S] [--text-only]
"""
import argparse
import csv
import re
import sys

from prefab_tree import build, parse, root_of

TWEEN_RE = re.compile(r"isSpeedBased")


def tweens(docs, gos, trs):
    """{transform_fid: endLocalPos} for every DOTweenAnimation in the file."""
    out = {}
    for fid, (cls, body) in docs.items():
        if cls != "114" or not TWEEN_RE.search(body):
            continue
        go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        tg = re.search(r"target: \{fileID: (-?\d+)\}", body)
        ev = re.search(r"endValueV3: \{x: ([-\d.eE+]+), y: ([-\d.eE+]+), z: ([-\d.eE+]+)\}", body)
        anim = re.search(r"animationType: (\d+)", body)
        rel = re.search(r"isRelative: (\d)", body)
        if not (go and ev and anim and anim.group(1) == "2"):  # 2 = LocalMove
            continue
        if rel and rel.group(1) == "1":
            continue  # relative: not resolvable without the start value
        target = tg.group(1) if tg and tg.group(1) != "0" else gos.get(go.group(1), {}).get("tr")
        if target in trs:
            out[target] = tuple(float(ev.group(i)) for i in (1, 2, 3))
    return out


def final_pos(t, end_local, pw, ph, ppivx, ppivy):
    """anchoredPosition after a LocalMove tween to end_local."""
    amin = t["amin"] or (0, 0)
    amax = t["amax"] or (0, 0)
    sd = t["size"] or (0, 0)
    piv = t["pivot"] or (0.5, 0.5)
    # localPos = -pivot*parentSize + anchorMin*parentSize + anchoredPos - sd*piv + size*piv
    # => anchoredPos = localPos + parentSize*ppiv - anchorMin*parentSize
    #                  + sd*piv - size*piv,  and size - sd = (amax-amin)*parentSize
    ax = end_local[0] + pw * ppivx - amin[0] * pw - (amax[0] - amin[0]) * pw * piv[0]
    ay = end_local[1] + ph * ppivy - amin[1] * ph - (amax[1] - amin[1]) * ph * piv[1]
    return (round(ax, 3), round(ay, 3))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--canvas", default="3096x1204")
    ap.add_argument("--csv", default=None)
    ap.add_argument("--grep", default=None)
    ap.add_argument("--text-only", action="store_true")
    ap.add_argument("--tweens", action="store_true", help="print the resolved tween shifts")
    a = ap.parse_args()

    cw, ch = (int(v) for v in a.canvas.lower().split("x"))
    docs, _ = parse(a.prefab)
    gos, trs = build(docs)
    root = root_of(trs)
    tw = tweens(docs, gos, trs)

    rows = []

    def walk(fid, parent_rect, parent_piv, depth):
        t = trs[fid]
        g = gos.get(t["go"], {})
        px, py, pw, ph = parent_rect
        ppivx, ppivy = parent_piv
        amin = t["amin"] or (0, 0)
        amax = t["amax"] or (0, 0)
        pos = t["pos"] or (0, 0)
        sd = t["size"] or (0, 0)
        piv = t["pivot"] or (0.5, 0.5)
        animated = fid in tw
        if animated:
            pos = final_pos(t, tw[fid], pw, ph, ppivx, ppivy)
        w = (amax[0] - amin[0]) * pw + sd[0]
        h = (amax[1] - amin[1]) * ph + sd[1]
        xmin = px + amin[0] * pw + pos[0] - sd[0] * piv[0]
        ymin = py + amin[1] * ph + pos[1] - sd[1] * piv[1]
        rect = (xmin, ymin, w, h)
        rows.append({
            "depth": depth,
            "name": g.get("name", "?"),
            "animated": animated,
            "active": g.get("active", True),
            "text": t.get("text") or "",
            "fontsize": t.get("fontsize"),
            "color": t.get("color"),
            "sprite": t.get("sprite"),
            "x": round(xmin, 1),
            "y": round(ch - (ymin + h), 1),
            "w": round(w, 1),
            "h": round(h, 1),
        })
        for c in t["children"]:
            if c in trs:
                walk(c, rect, piv, depth + 1)

    walk(root, (0, 0, cw, ch), (0.5, 0.5), 0)

    sel = rows
    if a.text_only:
        sel = [r for r in sel if r["text"].strip()]
    if a.grep:
        sel = [r for r in sel if a.grep in r["name"] or a.grep in r["text"]]

    print(f"# {a.prefab} — post-animation layout, canvas {cw}x{ch}, {len(rows)} nodes")
    if a.tweens:
        for fid, ev in tw.items():
            t = trs[fid]
            print(f"# tween -> {gos.get(t['go'], {}).get('name')!r} endLocal={ev} "
                  f"authored={t['pos']} -> final={final_pos(t, ev, cw, ch, 0.5, 0.5)}")
    print(f"{'x':>8} {'y':>7} {'w':>7} {'h':>6}  {'text/name'}")
    for r in sel:
        label = r["text"].replace("\n", "\\n") if r["text"].strip() else "<" + r["name"] + ">"
        if r["animated"]:
            label += "  [tween]"
        if not r["active"]:
            label += "  [inactive]"
        print(f"{r['x']:>8} {r['y']:>7} {r['w']:>7} {r['h']:>6}  {label[:70]}")

    if a.csv:
        with open(a.csv, "w", encoding="utf-8-sig", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)
        print(f"\nwrote {a.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
