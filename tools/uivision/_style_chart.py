"""Restyle the 状态统计 BarChart: design bar colour + readable text colours.

The chart is an XCharts `BarChart` (doc 4729833477886423242). Two things are wrong for a
dark panel:

  * m_ColorPalette starts with a dark blue, but the design's bars are #9CFF07
    (that colour covers 14k px of the design's chart area, sampled from the 2x PNG).
  * every m_TextColor is Unity's default dark grey (#515050), so the axis labels and
    legend are nearly invisible against the navy panel; the design uses white.

Unity serialises Color32 as `rgba: <uint>` where the byte order is R, G, B, A from the
low byte up.
"""
import re

P = "Assets/UIPerfabs/安全看板.prefab"
DOC = "--- !u!114 &4729833477886423242"
BAR = (0x9C, 0xFF, 0x07, 0xFF)          # design bar colour
TEXT = (0xE6, 0xF0, 0xFF, 0xFF)         # light text for a dark panel


def pack(c):
    r, g, b, a = c
    return r | (g << 8) | (b << 16) | (a << 24)


raw = open(P, encoding="utf-8", errors="replace").read()
st = raw.index(DOC)
en = raw.find("--- !u!", st + 12)
en = len(raw) if en < 0 else en
blk = raw[st:en]

# 1) first palette colour -> design bar colour
pal = re.search(r"(  m_ColorPalette:\n)((?:    - serializedVersion: 2\n      rgba: \d+\n)+)", blk)
if not pal:
    print("!! palette not found")
    raise SystemExit(1)
entries = re.findall(r"rgba: (\d+)", pal.group(2))
print("palette 原首色 rgba =", entries[0], "-> #%02X%02X%02X" % (
    int(entries[0]) & 0xFF, (int(entries[0]) >> 8) & 0xFF, (int(entries[0]) >> 16) & 0xFF))
new_first = re.sub(r"rgba: \d+", f"rgba: {pack(BAR)}", pal.group(2), count=1)
blk = blk[:pal.start(2)] + new_first + blk[pal.end(2):]

# 2) all text colours -> light
before = blk.count("m_TextColor")
blk, n = re.subn(r"(m_TextColor: \{r: )[\d.]+(, g: )[\d.]+(, b: )[\d.]+(, a: )[\d.]+(\})",
                 r"\g<1>0.902\g<2>0.941\g<3>1\g<4>1\g<5>", blk)
print(f"m_TextColor 替换 {n}/{before}")

open(P, "w", encoding="utf-8", newline="").write(raw[:st] + blk + raw[en:])

# verify
raw2 = open(P, encoding="utf-8", errors="replace").read()
st2 = raw2.index(DOC)
en2 = raw2.find("--- !u!", st2 + 12)
en2 = len(raw2) if en2 < 0 else en2
b2 = raw2[st2:en2]
first = re.search(r"  m_ColorPalette:\n    - serializedVersion: 2\n      rgba: (\d+)", b2).group(1)
print("palette 新首色 rgba =", first, "-> #%02X%02X%02X" % (
    int(first) & 0xFF, (int(first) >> 8) & 0xFF, (int(first) >> 16) & 0xFF))
print("首个 m_TextColor:", re.search(r"m_TextColor: .*", b2).group(0).strip())
