# -*- coding: utf-8 -*-
"""给 XCharts RingChart 的 serie 灌假数据（改 m_Name 与 m_Data 数值）。

用法: _fake_ring.py <prefab> <chart-fileID> "名字=值" ["名字=值" ...]
只改前 N 个 SerieData，其余保持不变。
"""
import re
import sys

path, fid = sys.argv[1], sys.argv[2]
pairs = []
for a in sys.argv[3:]:
    name, val = a.rsplit("=", 1)
    ignore = name.startswith("!")
    if ignore:
        name = name[1:]
    pairs.append((name, val, ignore))

txt = open(path, encoding="utf-8-sig").read()
parts = re.split(r"(?m)^--- ", txt)
hit = None
for i, p in enumerate(parts):
    if p.startswith("!u!114 &" + fid):
        hit = i
        break
if hit is None:
    sys.exit("!! chart component not found: " + fid)
doc = parts[hit]
orig = doc


def esc(s):
    out = []
    for ch in s:
        out.append(ch if ord(ch) < 128 else "\\u%04X" % ord(ch))
    return '"' + "".join(out) + '"'


# 逐个 SerieData 块处理：从 "- m_Index: N" 到下一个 "- m_Index:" 或块尾
lines = doc.split("\n")
starts = [i for i, l in enumerate(lines) if re.match(r"^      - m_Index: \d+$", l)]
ends = starts[1:] + [len(lines)]
changed = 0
for k, (name, val, ignore) in enumerate(pairs):
    if k >= len(starts):
        break
    s, e = starts[k], ends[k]
    for i in range(s, e):
        if re.match(r"^        m_Name:", lines[i]):
            lines[i] = "        m_Name: " + esc(name)
        elif re.match(r"^        m_Ignore:", lines[i]):
            lines[i] = "        m_Ignore: " + ("1" if ignore else "0")
        elif re.match(r"^        m_Data:$", lines[i]):
            # 紧跟的 "- 数字" 行全部替换成一个值
            j = i + 1
            while j < e and re.match(r"^        - -?[\d.]+$", lines[j]):
                j += 1
            lines[i + 1:j] = ["        - " + val]
            break
    changed += 1

doc = "\n".join(lines)
parts[hit] = doc
if doc == orig:
    sys.exit("!! nothing changed")
out = parts[0] + "".join("--- " + p for p in parts[1:])
open(path, "w", encoding="utf-8", newline="\n").write(out)
print("patched %d SerieData in %s" % (changed, fid))
