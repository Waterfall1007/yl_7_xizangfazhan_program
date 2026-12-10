"""Dump the XCharts config blocks (serie / legend / title / label) of a chart node.

Usage: python _probe_chart.py PREFAB "Left/bg/设备状态统计/RingChart"
Prints, for each child whose name looks like a chart config node, the lines that
carry the settings we actually tune (radius, ring, show, location, item size, font).
"""
import re
import sys

from apply_rect import layout

KEYS = re.compile(
    r"radius|Radius|ring|Ring|show|Show|location|Location|itemWidth|itemHeight|"
    r"ItemWidth|ItemHeight|fontSize|FontSize|iconStyle|IconStyle|center|Center|"
    r"position|Position|align|Align|title|Title|legend|Legend|formatter|Formatter|"
    r"label|Label|width|Width|height|Height|color|Color|name|Name", re.I)


def main() -> int:
    prefab, target = sys.argv[1], sys.argv[2]
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    hits = [f for f, r in rows.items() if r.get("name") == target.split("/")[-1]]
    if not hits:
        print("no such node")
        return 1
    fid = hits[0]
    go = trs[fid]["go"]

    def kids_of(g):
        for f, r in rows.items():
            if trs[f].get("parent") == g:
                yield f

    def comps_of(g):
        out = []
        for did, (cls, body) in docs.items():
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if m and m.group(1) == g:
                out.append((did, cls, body))
        return out

    def walk(g, depth=0, maxdepth=2):
        name = rows.get(next((f for f in rows if trs[f]["go"] == g), ""), {}).get("name", "?")
        for did, cls, body in comps_of(g):
            if cls != "114":
                continue
            gd = re.search(r"m_Script: \{fileID: \d+, guid: (\w+)", body)
            print(f"{'  ' * depth}{name} [{did}] script {gd.group(1)[:8] if gd else '?'}")
            for line in body.splitlines():
                s = line.strip()
                if s and KEYS.match(s) and not s.startswith("m_GameObject"):
                    print(f"{'  ' * depth}    {s}")
        if depth >= maxdepth:
            return
        for f in kids_of(g):
            walk(trs[f]["go"], depth + 1, maxdepth)

    walk(go)
    return 0


if __name__ == "__main__":
    sys.exit(main())
