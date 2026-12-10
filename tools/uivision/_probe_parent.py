"""Print the parent chain of a node, plus each ancestor's rect.

Usage: python _probe_parent.py PREFAB <RectTransform fileID>
"""
import sys

from apply_rect import layout


def main() -> int:
    prefab, fid = sys.argv[1], sys.argv[2]
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    cur = fid
    chain = []
    seen = set()
    while cur in trs and cur not in seen:
        seen.add(cur)
        r = rows.get(cur, {})
        x, y, w, h = r.get("rect", (None, None, None, None))
        chain.append((cur, r.get("name"), round(x, 1), round(y, 1), round(w, 1), round(h, 1)))
        cur = r.get("parent")
    for c in reversed(chain):
        print(f"{c[1]!r:28} {c[0]:>20}  @({c[2]},{c[3]}) {c[4]}x{c[5]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
