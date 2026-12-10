# -*- coding: utf-8 -*-
"""设置某个节点 RectTransform 的 m_LocalScale。

用法:
  python _set_scale2.py <prefab> --node 'a/b/c' --scale 1
  python _set_scale2.py <prefab> --list          # 列出所有非 1 缩放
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
    ap.add_argument("--node", action="append", default=[])
    ap.add_argument("--scale", default=None)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    raw = open(a.prefab, encoding="utf-8", errors="replace").read()

    if a.list:
        for fid, (cls, body) in docs.items():
            if cls != "224":
                continue
            m = re.search(r"m_LocalScale: \{x: ([\d.eE+-]+), y: ([\d.eE+-]+)", body)
            if not m:
                continue
            x, y = float(m.group(1)), float(m.group(2))
            if abs(x - 1) < 1e-4 and abs(y - 1) < 1e-4:
                continue
            go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            name = gos.get(go.group(1), {}).get("name", "?") if go else "?"
            print("  RT %s  GO=%s  scale=(%s, %s)" % (fid, name, m.group(1), m.group(2)))
        return 0

    if not (a.node and a.scale):
        print("需要 --node 与 --scale")
        return 1

    out = raw
    for spec in a.node:
        hits = find(rows, spec)
        if len(hits) != 1:
            print("!! %r: %d matches" % (spec, len(hits)))
            return 1
        fid = hits[0]
        start = out.index("--- !u!224 &%s" % fid)
        end = block_end(out, start)
        block = out[start:end]
        s = float(a.scale)
        new, n = re.subn(r"m_LocalScale: \{x: [\d.eE+-]+, y: [\d.eE+-]+, z: [\d.eE+-]+\}",
                         "m_LocalScale: {x: %s, y: %s, z: 1}" % (s, s), block, count=1)
        if n == 0:
            print("!! %s: no m_LocalScale" % spec)
            return 1
        out = out[:start] + new + out[end:]
        print("~ %s: scale -> %s" % (spec, s))

    open(a.prefab, "w", encoding="utf-8", newline="").write(out)
    print("wrote", a.prefab)
    return 0


if __name__ == "__main__":
    sys.exit(main())
