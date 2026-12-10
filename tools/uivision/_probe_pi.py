# -*- coding: utf-8 -*-
"""列出 prefab 里所有嵌套 PrefabInstance 的父节点、修改项（m_Modifications）。

用法: _probe_pi.py <prefab> [--full]
  默认每条只打印 父节点名 + 修改项数量；--full 打印全部 target/propertyPath/value。
"""
import re
import sys

path = sys.argv[1]
full = "--full" in sys.argv
txt = open(path, encoding="utf-8-sig").read()
docs = {}
for d in re.split(r"(?m)^--- ", txt):
    m = re.match(r"!u!(\d+) &(\d+)", d)
    if m:
        docs[m.group(2)] = (int(m.group(1)), d)


def unescape(s):
    try:
        return s.encode().decode("unicode_escape")
    except Exception:
        return s


def name_of_tf(tf):
    cls, d = docs.get(tf, (None, ""))
    m = re.search(r"(?m)^  m_GameObject: \{fileID: (\d+)\}", d)
    if not m:
        return "?<stripped>"
    gid = m.group(1)
    gd = docs.get(gid, (None, ""))[1]
    m2 = re.search(r"(?m)^  m_Name: (.*)$", gd)
    n = unescape(m2.group(1).strip().strip('"')) if m2 else "?"
    return n


print("# %s" % path)
for fid, (cls, d) in docs.items():
    if cls != 1001:
        continue
    mp = re.search(r"(?m)^\s*m_TransformParent: \{fileID: (\d+)\}", d)
    parent = name_of_tf(mp.group(1)) if mp else "?"
    mods = re.findall(
        r"(?ms)- target: \{fileID: (-?\d+), guid: ([0-9a-f]+), type: \d+\}\s*\n\s*propertyPath: (.*?)\s*\n\s*value: (.*?)\s*\n\s*objectReference: \{fileID: (-?\d+)\}",
        d,
    )
    src = re.search(r"(?m)^\s*m_SourcePrefab: \{fileID: \d+, guid: ([0-9a-f]+)", d)
    print("  PI %s  parent=%s  source=%s  mods=%d" % (fid, parent, src.group(1)[:8] if src else "?", len(mods)))
    if full:
        for t, g, pp, v, o in mods:
            print("      %-28s = %s%s" % (pp, v, "" if o == "0" else "  ->ref " + o))
