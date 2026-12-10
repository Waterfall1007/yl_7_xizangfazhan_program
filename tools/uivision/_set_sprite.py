# -*- coding: utf-8 -*-
"""把某个节点的 Image m_Sprite 设为指定 guid（支持原本 m_Sprite: {fileID: 0} 的情况）。

用法:
  python _set_sprite.py <prefab> --node 'Left/bg/面板底' --guid 79d071... [--raycast 0]
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_rect import layout, find  # noqa: E402


def block_end(raw, start):
    nxt = raw.find("\n--- ", start + 4)
    return len(raw) if nxt < 0 else nxt + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--node", action="append", required=True)
    ap.add_argument("--guid", required=True)
    ap.add_argument("--raycast", default=None)
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    raw = open(a.prefab, encoding="utf-8", errors="replace").read()
    out = raw
    for spec in a.node:
        hits = find(rows, spec)
        if len(hits) != 1:
            print("!! %r: %d matches" % (spec, len(hits)))
            return 1
        go = trs[hits[0]]["go"]
        comp = None
        for did, (cls, body) in docs.items():
            if cls != "114" or "m_Sprite:" not in body:
                continue
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if m and m.group(1) == go:
                comp = did
                break
        if comp is None:
            print("!! %s: no Image component" % spec)
            return 1
        start = raw.index("--- !u!114 &%s" % comp)
        end = block_end(raw, start)
        block = out[start:end]
        new, n = re.subn(r"m_Sprite: \{[^}]*\}",
                         "m_Sprite: {fileID: 21300000, guid: %s, type: 3}" % a.guid,
                         block, count=1)
        if n == 0:
            print("!! %s: no m_Sprite line" % spec)
            return 1
        if a.raycast is not None:
            new = re.sub(r"^  m_RaycastTarget: \d",
                         "  m_RaycastTarget: %s" % a.raycast, new, count=1, flags=re.M)
        out = out[:start] + new + out[end:]
        print("~ %s: sprite -> %s" % (spec, a.guid[:8]))

    open(a.prefab, "w", encoding="utf-8", newline="").write(out)
    print("wrote", a.prefab)
    return 0


if __name__ == "__main__":
    sys.exit(main())
