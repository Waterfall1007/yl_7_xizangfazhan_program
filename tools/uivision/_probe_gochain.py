# -*- coding: utf-8 -*-
"""给一个 GameObject fileID，打印它在 prefab 里的父链（从根到它）与矩形。

用法: _probe_gochain.py <prefab> <gameObject-fileID>
"""
import re
import sys

path, goid = sys.argv[1], sys.argv[2]
txt = open(path, encoding="utf-8-sig").read()
docs = {}
for d in re.split(r"(?m)^--- ", txt):
    m = re.match(r"!u!(\d+) &(\d+)", d)
    if m:
        docs[m.group(2)] = (int(m.group(1)), d)


def field(doc, name):
    m = re.search(r"(?m)^  %s: (.*)$" % re.escape(name), doc)
    return m.group(1).strip() if m else None


def ref(doc, name):
    v = field(doc, name)
    if not v:
        return None
    m = re.search(r"fileID: (\d+)", v)
    return m.group(1) if m else None


# 找该 GO 的 Transform
tf = None
for fid, (cls, d) in docs.items():
    if cls in (4, 224) and ref(d, "m_GameObject") == goid:
        tf = fid
        break
if tf is None:
    sys.exit("!! 找不到 GO %s 的 Transform" % goid)

chain = []
cur = tf
while cur and cur != "0":
    cls, d = docs.get(cur, (None, None))
    if d is None:
        chain.append(("?", "?", "?"))
        break
    gid = ref(d, "m_GameObject")
    name = "?"
    if gid and gid in docs:
        name = field(docs[gid][1], "m_Name") or "?"
        try:
            name = name.encode().decode("unicode_escape")
        except Exception:
            pass
        name = name.strip('"')
    size = field(d, "m_SizeDelta") or field(d, "m_Size")
    chain.append((cur, name, size))
    cur = ref(d, "m_Father")

print("# %s → GO %s（%d 层）" % (path, goid, len(chain)))
for i, (fid, name, size) in enumerate(reversed(chain)):
    print("%s%s  (tf %s)  sizeDelta=%s" % ("  " * i, name, fid, size))
