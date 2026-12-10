"""Enable / disable one component on a node (by component script guid).

Why: layout groups (Horizontal/VerticalLayoutGroup, GridLayoutGroup, ContentSizeFitter)
silently overwrite child rects at runtime, so a rect edit looks "unchanged". Disabling
the component keeps the node and its children alive while letting the stored rects win.

Usage:
  python set_comp.py PREFAB --node "Left/bg/Changebuttons" \
      --guid 30649d3a9faa99c48a7b1166b86bf2a0 --enabled 0
  python set_comp.py PREFAB --node 6882171492260189058 --guid ... --enabled 0 --dry-run

`--node` accepts a name path, a unique substring, or an exact RectTransform fileID.
"""
import argparse
import re
import sys

from apply_rect import block_end, find, layout

LAYOUT_GROUPS = {
    "30649d3a9faa99c48a7b1166b86bf2a0": "HorizontalLayoutGroup",
    "59f8146938fff824cb5fd77236b75775": "VerticalLayoutGroup",
    "8a8695521f0d02e499659fee002a26c2": "GridLayoutGroup",
    "3245ec927659c4140ac4f8d17403cc18": "ContentSizeFitter",
    "3312d7739989d2b4e91e6319e9a96d76": "RectMask2D",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--node", required=True)
    ap.add_argument("--guid", required=True, help="component script guid")
    ap.add_argument("--enabled", default="0", choices=["0", "1"])
    ap.add_argument("--list-comps", action="store_true", help="just list the node's components")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    hits = find(rows, a.node)
    if len(hits) != 1:
        print(f"!! {a.node!r}: {len(hits)} matches")
        return 1
    fid = hits[0]
    go = trs[fid]["go"]
    name = rows[fid]["name"]

    if a.list_comps:
        for did, (cls, body) in docs.items():
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if not m or m.group(1) != go:
                continue
            g = re.search(r"m_Script: \{fileID: \d+, guid: (\w+)", body)
            guid = g.group(1) if g else ""
            print(f"  [{cls}] {did} {LAYOUT_GROUPS.get(guid, guid[:8])}")
        return 0

    comp = None
    for did, (cls, body) in docs.items():
        if a.guid not in body:
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if m and m.group(1) == go:
            comp = did
            break
    if comp is None:
        print(f"!! {name}: no component with guid {a.guid}")
        return 1

    raw = open(a.prefab, encoding="utf-8", errors="replace").read()
    start = raw.index(f"--- !u!114 &{comp}")
    end = block_end(raw, start)
    block = raw[start:end]
    new, n = re.subn(r"^  m_Enabled: \d", f"  m_Enabled: {a.enabled}", block, count=1, flags=re.M)
    label = LAYOUT_GROUPS.get(a.guid, a.guid[:8])
    if n == 0 or new == block:
        print(f"~ {name}: {label} 已经是 {a.enabled}，跳过")
        return 0
    print(f"~ {name}: {label} m_Enabled -> {a.enabled}")
    if a.dry_run:
        print("(dry run)")
        return 0
    open(a.prefab, "w", encoding="utf-8", newline="").write(raw[:start] + new + raw[end:])
    print(f"wrote {a.prefab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
