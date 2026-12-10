"""把「全屏 / 移除」按钮锚定到列表项（videoitem）的右上角。

之前用 apply_rect 按"绝对坐标"设，但它是拿 videoitem 的**存档坐标**(2474.2,547.35) 反解的；
运行时布局组会把 videoitem 摆到 (2662.7,180.06)，偏移量就错了，按钮被推到列表项外面。

改为纯相对锚定，和父节点在哪无关：
    buttons     锚点 (0,0)-(1,1)  铺满 videoitem
    全屏        锚点 (0,1) 轴心 (0,1) -> 相对 videoitem 左上角 (344, -16)
    移除        同上，x = 331（全屏左边 4px）

16 = 上边距 12 + 内缩 4
344 = 左右边距 20 + 容器宽 337 - 按钮 9 - 内缩 4
"""
import re
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
ITEM = "Right/bg (1)/视频墙/videos/videoitem"
BUTTON_SIZE = 9.0
BTN_X = 344.0
BTN_X2 = 331.0
BTN_Y = -16.0

sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse


def set_rect_fields(fid, anchor_min, anchor_max, pivot, size, pos):
    """直接改 RectTransform 的五个字段。"""
    raw = open(P, encoding="utf-8", errors="replace").read()
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    blk = re.sub(r"m_AnchorMin: \{[^}]*\}", "m_AnchorMin: {x: %g, y: %g}" % anchor_min, blk)
    blk = re.sub(r"m_AnchorMax: \{[^}]*\}", "m_AnchorMax: {x: %g, y: %g}" % anchor_max, blk)
    blk = re.sub(r"m_Pivot: \{[^}]*\}", "m_Pivot: {x: %g, y: %g}" % pivot, blk)
    blk = re.sub(r"m_SizeDelta: \{[^}]*\}", "m_SizeDelta: {x: %g, y: %g}" % size, blk)
    blk = re.sub(r"m_AnchoredPosition: \{[^}]*\}", "m_AnchoredPosition: {x: %g, y: %g}" % pos, blk)
    open(P, "w", encoding="utf-8", newline="").write(raw[:st] + blk + raw[en:])


for suf in ("", " (1)", " (2)", " (3)"):
    docs, gos, trs, rows, root = layout(P, 3096, 1204)
    b_fid = find(rows, ITEM + suf + "/buttons")[0]
    a_fid = find(rows, ITEM + suf + "/buttons/全屏")[0]
    r_fid = find(rows, ITEM + suf + "/buttons/移除")[0]

    # 1) buttons 铺满 videoitem
    set_rect_fields(b_fid, (0, 0), (1, 1), (0.5, 0.5), (0, 0), (0, 0))
    # 2) 全屏：锚父节点左上角
    set_rect_fields(a_fid, (0, 1), (0, 1), (0, 1), (BUTTON_SIZE, BUTTON_SIZE), (BTN_X, BTN_Y))
    # 3) 移除：全屏左边
    set_rect_fields(r_fid, (0, 1), (0, 1), (0, 1), (BUTTON_SIZE, BUTTON_SIZE), (BTN_X2, BTN_Y))
    print("  videoitem%-5s buttons 铺满 / 全屏 x=%g / 移除 x=%g  y=%g" % (suf, BTN_X, BTN_X2, BTN_Y))

print()
print("完成")
