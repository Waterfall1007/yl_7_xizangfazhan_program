"""把「全屏 / 移除」按钮钉在视频容器（Image (1)）的右上角内部。

之前 buttons 用 stretch 锚点，运行时它的实际矩形取决于父节点，导致 344 的偏移落到列表项外。
现在给 buttons 一个**明确的尺寸和位置**，等于容器的矩形：

    buttons  锚点(0,1) 轴心(0,1) 尺寸(337,189) 位置(20,-12)
             —— 正好覆盖容器（容器相对 videoitem 左上角是 20,12，尺寸 337x189）

    全屏     锚点(0,1) 轴心(0,1) 尺寸(9,9) 位置(324,-4)
             324 = 337 - 9 - 4 ；-4 = 距容器上沿 4
    移除     同尺寸，位置(311,-4)（全屏左边 4px）

这样按钮相对容器的位置就完全确定，与 videoitem 实际多大、摆在哪都无关。
"""
import re
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
ITEM = "Right/bg (1)/视频墙/videos/videoitem"
W, H = 337.0, 189.0
OX, OY = 20.0, -12.0
BTN, INSET = 9.0, 4.0

sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse


def set_rect(fid, amin, amax, pivot, size, pos):
    raw = open(P, encoding="utf-8", errors="replace").read()
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    blk = re.sub(r"m_AnchorMin: \{[^}]*\}", "m_AnchorMin: {x: %g, y: %g}" % amin, blk)
    blk = re.sub(r"m_AnchorMax: \{[^}]*\}", "m_AnchorMax: {x: %g, y: %g}" % amax, blk)
    blk = re.sub(r"m_Pivot: \{[^}]*\}", "m_Pivot: {x: %g, y: %g}" % pivot, blk)
    blk = re.sub(r"m_SizeDelta: \{[^}]*\}", "m_SizeDelta: {x: %g, y: %g}" % size, blk)
    blk = re.sub(r"m_AnchoredPosition: \{[^}]*\}", "m_AnchoredPosition: {x: %g, y: %g}" % pos, blk)
    open(P, "w", encoding="utf-8", newline="").write(raw[:st] + blk + raw[en:])


for suf in ("", " (1)", " (2)", " (3)"):
    docs, gos, trs, rows, root = layout(P, 3096, 1204)
    b = find(rows, ITEM + suf + "/buttons")[0]
    a = find(rows, ITEM + suf + "/buttons/全屏")[0]
    r = find(rows, ITEM + suf + "/buttons/移除")[0]

    set_rect(b, (0, 1), (0, 1), (0, 1), (W, H), (OX, OY))
    set_rect(a, (0, 1), (0, 1), (0, 1), (BTN, BTN), (W - BTN - INSET, -INSET))
    set_rect(r, (0, 1), (0, 1), (0, 1), (BTN, BTN), (W - 2 * BTN - 2 * INSET, -INSET))
    print("  videoitem%-5s buttons (%g,%g) %gx%g   全屏 x=%g  y=-%g   移除 x=%g" % (
        suf, OX, OY, W, H, W - BTN - INSET, INSET, W - 2 * BTN - 2 * INSET))

print()
print("完成")
