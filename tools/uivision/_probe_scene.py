"""一次性排查：在场景里找某个 GameObject 名字，打印其子树（名字 + active）。
用法：python _probe_scene.py <scene> <名字> [depth]"""
import sys
from prefab_tree import parse, build

P, TARGET = sys.argv[1], sys.argv[2]
DEPTH = int(sys.argv[3]) if len(sys.argv) > 3 else 3

docs, _ = parse(P)
gos, trs = build(docs)
hits = [f for f, g in gos.items() if g["name"] == TARGET]
print(f"# {P}\n  {len(docs)} docs / {len(gos)} GO / 命中 {len(hits)} 个 {TARGET!r}")


def walk(fid, depth):
    g = gos.get(fid, {})
    t = trs.get(g.get("tr") or "", {})
    kids = [c for c in t.get("children", []) if c in trs]
    print(f"{'  ' * depth}{g.get('name')}{'' if g.get('active', True) else '  [inactive]'}"
          f"  pos={t.get('pos')} size={t.get('size')}"
          f"{'  kids=' + str(len(kids)) if kids else ''}")
    if depth < DEPTH:
        for c in kids:
            cg = gos.get(trs[c]["go"], {})
            walk(cg["id"], depth + 1)


for h in hits[:3]:
    walk(h, 0)
