"""一次性排查：打印一个 prefab 的顶层结构（绝对矩形 + 子节点数）。
用法：python _probe_page.py <prefab> [depth]"""
import sys
from prefab_tree import parse, build, root_of

P = sys.argv[1]
DEPTH = int(sys.argv[2]) if len(sys.argv) > 2 else 2
CW, CH = 3096, 1204

docs, _ = parse(P)
gos, trs = build(docs)
root = root_of(trs)
print(f"# {P}\n  {len(docs)} docs / {len(gos)} GameObject")


def rect_of(fid, parent):
    t = trs[fid]
    px, py, pw, ph = parent
    amin, amax = t["amin"] or (0, 0), t["amax"] or (0, 0)
    pos, sd, piv = t["pos"] or (0, 0), t["size"] or (0, 0), t["pivot"] or (0.5, 0.5)
    w = (amax[0] - amin[0]) * pw + sd[0]
    h = (amax[1] - amin[1]) * ph + sd[1]
    xmin = px + amin[0] * pw + pos[0] - sd[0] * piv[0]
    ymin = py + amin[1] * ph + pos[1] - sd[1] * piv[1]
    return (xmin, ymin, w, h)


def walk(fid, parent, depth):
    t = trs[fid]
    g = gos.get(t["go"], {})
    r = rect_of(fid, parent)
    x, y, w, h = r
    kids = [c for c in t["children"] if c in trs]
    label = (t.get("text") or "").replace("\n", "\\n")[:28]
    print(f"{'  ' * depth}{g.get('name', '?')}  @({x:.1f},{CH - (y + h):.1f}) {w:.1f}x{h:.1f}"
          f"{'' if g.get('active', True) else '  [inactive]'}"
          f"{'  kids=' + str(len(kids)) if kids else ''}"
          f"{'  text=' + repr(label) if label.strip() else ''}")
    if depth < DEPTH:
        for c in kids:
            walk(c, r, depth + 1)


walk(root, (0, 0, CW, CH), 0)
