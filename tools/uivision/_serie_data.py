# -*- coding: utf-8 -*-
"""打印 XCharts Serie 组件里每个 SerieData 的名字与数值。

用法: _serie_data.py <prefab> <serie-component-fileID>
"""
import re
import sys

path, fid = sys.argv[1], sys.argv[2]
txt = open(path, encoding="utf-8-sig").read()
doc = None
for d in re.split(r"(?m)^--- ", txt):
    if d.startswith("!u!114 &" + fid):
        doc = d
        break
if doc is None:
    sys.exit("!! not found " + fid)

lines = doc.split("\n")
in_data = False
cur = None
items = []
for ln in lines:
    if re.match(r"^      m_Data:$", ln):
        in_data = True
        continue
    if in_data:
        m = re.match(r"^      - m_Index: (\d+)$", ln)
        if m:
            cur = {"index": int(m.group(1)), "name": "", "vals": []}
            items.append(cur)
            continue
        if cur is not None:
            m = re.match(r"^        m_Name: (.*)$", ln)
            if m:
                cur["name"] = m.group(1).strip()
                continue
            m = re.match(r"^        - (-?[\d.]+)$", ln)
            if m:
                cur["vals"].append(m.group(1))
                continue
        if re.match(r"^      [a-zA-Z_]", ln) and not ln.startswith("      - "):
            break
for it in items:
    print("index %d  name=%r  data=%s" % (it["index"], it["name"], it["vals"]))
