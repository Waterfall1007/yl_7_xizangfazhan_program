"""Print the raw MonoBehaviour blocks attached to the named children of a node.

Usage: python _probe_block.py PREFAB "RingChart" serie legend0
Prints each matching component's YAML body so XCharts field names are visible.
"""
import re
import sys

from apply_rect import layout


def main() -> int:
    prefab = sys.argv[1]
    parent_name = sys.argv[2]
    wanted = set(sys.argv[3:])
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)

    name_of = {f: r.get("name") for f, r in rows.items()}
    go_of = {f: trs[f]["go"] for f in rows}

    # map GO -> child names, using m_Children of the parent RectTransform
    parent = next(f for f, n in name_of.items() if n == parent_name)
    raw = open(prefab, encoding="utf-8", errors="replace").read()
    body = docs.get(parent, ("", ""))[1]
    kids = re.findall(r"- \{fileID: (\d+)\}", body[body.index("m_Children:"):body.index("m_Father:")])

    for k in kids:
        nm = name_of.get(k, "?")
        if nm not in wanted:
            continue
        g = go_of[k]
        for did, (cls, b) in docs.items():
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
            if cls == "114" and m and m.group(1) == g:
                start = raw.index(f"--- !u!114 &{did}")
                end = raw.index("\n--- ", start + 10)
                print(f"===== child {nm} comp {did} =====")
                print(raw[start:end])
    return 0


if __name__ == "__main__":
    sys.exit(main())
