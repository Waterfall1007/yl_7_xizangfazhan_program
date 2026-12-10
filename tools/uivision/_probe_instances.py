"""Report where the PrefabInstance (nested prefab) documents sit in a prefab.

Usage: python _probe_instances.py PREFAB
"""
import re
import sys

from apply_rect import layout


def main() -> int:
    prefab = sys.argv[1]
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    name_of = {trs[f]["go"]: r.get("name") for f, r in rows.items()}
    raw = open(prefab, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"--- !u!1001 &(\d+)\n(.*?)(?=\n--- )", raw, re.S):
        did, body = m.group(1), m.group(2)
        parent = re.search(r"m_TransformParent: \{fileID: (-?\d+)\}", body)
        src = re.search(r"m_SourcePrefab: \{fileID: \d+, guid: (\w+)", body)
        pid = parent.group(1) if parent else "?"
        pname = name_of.get(pid, "?")
        print(f"PrefabInstance {did} parent={pid} ({pname}) source={src.group(1) if src else '?'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
