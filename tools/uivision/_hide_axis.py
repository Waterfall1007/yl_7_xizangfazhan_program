"""Hide the chart's axis lines / ticks / split lines and the data-zoom scrollbar.

The design shows only the axis LABELS (0/60/…/300 and the category names) — no axis
line, no tick marks, no grid, and no scrollbar under the plot. XCharts serialises those
as nested blocks inside the BarChart component:

    m_XAxes / m_YAxes -> m_AxisLine:  { m_Show: 1 }
                         m_AxisTick:  { m_Show: 1 }
                         m_SplitLine:{ m_Show: 1 }
                         m_AxisLabel:{ m_Show: 1 }   <- keep
    m_DataZooms       -> m_Enable / m_Show

Only the nested m_Show of those three blocks is flipped; axis labels stay on.
"""
import re

P = "Assets/UIPerfabs/安全看板.prefab"
DOC = "--- !u!114 &4729833477886423242"

raw = open(P, encoding="utf-8", errors="replace").read()
st = raw.index(DOC)
en = raw.find("--- !u!", st + 12)
en = len(raw) if en < 0 else en
blk = raw[st:en]

total = 0
for key in ("m_AxisLine:", "m_AxisTick:", "m_SplitLine:"):
    pat = re.compile(r"(\n[ \t]*" + re.escape(key) + r"\n[ \t]*m_Show: )1")
    blk, n = pat.subn(r"\g<1>0", blk)
    total += n
    print(f"{key:16} m_Show 1->0  x{n}")

# data zoom (the scrollbar under the plot)
dz = re.search(r"(\n[ \t]*m_DataZooms:)", blk)
if dz:
    seg_start = dz.start()
    nxt = re.search(r"\n[ \t]*m_(VisualMaps|Vessels):", blk[seg_start:])
    seg_end = seg_start + (nxt.start() if nxt else len(blk))
    seg = blk[seg_start:seg_end]
    seg2, n1 = re.subn(r"(\n[ \t]*m_Enable: )1", r"\g<1>0", seg)
    seg2, n2 = re.subn(r"(\n[ \t]*m_Show: )1", r"\g<1>0", seg2)
    blk = blk[:seg_start] + seg2 + blk[seg_end:]
    total += n1 + n2
    print(f"m_DataZooms    m_Enable 1->0 x{n1}, m_Show 1->0 x{n2}")
else:
    print("!! m_DataZooms not found")

open(P, "w", encoding="utf-8", newline="").write(raw[:st] + blk + raw[en:])
print("总改动", total)
