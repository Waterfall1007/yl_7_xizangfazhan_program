"""把「全屏 / 移除」按钮从 buttons 移到视频容器 Image (1) 下，并以容器右上角锚定。

为什么：按钮之前挂在 buttons 下，而 buttons/videoitem 的运行时矩形受布局组影响，
锚点(1,1) 解析出来的位置不可控，表现是"跑到顶部中间"。
挂到容器 Image (1)（337x189，尺寸固定）下之后，锚点(1,1)+轴心(1,1)+位置(-4,-4)
就是容器右上角内缩 4px，完全确定。

渲染顺序：VLC 的 screen 是运行时加到 Image (1) 下的，会排在按钮之后把它盖住，
所以脚本里同时把 screen 移到最前面（SetAsFirstSibling），让按钮画在最上层。
"""
import re
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
ITEM = "Right/bg (1)/视频墙/videos/videoitem"
BTN, INSET = 9.0, 4.0

sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse


def children_of(raw, fid):
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    m = re.search(r"m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)", blk)
    return re.findall(r"fileID: (-?\d+)", m.group(1)) if m else []


def set_children(raw, fid, ids):
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    body = "".join("  - {fileID: %s}\n" % i for i in ids)
    new = re.sub(r"m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)", "m_Children:\n" + body, blk, count=1)
    return raw[:st] + new + raw[en:]


def set_father(raw, fid, father):
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    new = re.sub(r"m_Father: \{fileID: -?\d+\}", "m_Father: {fileID: %s}" % father, blk, count=1)
    return raw[:st] + new + raw[en:]


def set_rect(raw, fid, amin, amax, pivot, size, pos):
    st = raw.index("--- !u!224 &%s" % fid)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    blk = re.sub(r"m_AnchorMin: \{[^}]*\}", "m_AnchorMin: {x: %g, y: %g}" % amin, blk)
    blk = re.sub(r"m_AnchorMax: \{[^}]*\}", "m_AnchorMax: {x: %g, y: %g}" % amax, blk)
    blk = re.sub(r"m_Pivot: \{[^}]*\}", "m_Pivot: {x: %g, y: %g}" % pivot, blk)
    blk = re.sub(r"m_SizeDelta: \{[^}]*\}", "m_SizeDelta: {x: %g, y: %g}" % size, blk)
    blk = re.sub(r"m_AnchoredPosition: \{[^}]*\}", "m_AnchoredPosition: {x: %g, y: %g}" % pos, blk)
    return raw[:st] + blk + raw[en:]


for suf in ("", " (1)", " (2)", " (3)"):
    docs, gos, trs, rows, root = layout(P, 3096, 1204)
    img = find(rows, ITEM + suf + "/Image (1)")[0]
    btns = find(rows, ITEM + suf + "/buttons")[0]
    a = find(rows, ITEM + suf + "/buttons/全屏")[0]
    r = find(rows, ITEM + suf + "/buttons/移除")[0]

    raw = open(P, encoding="utf-8", errors="replace").read()
    # 从 buttons 摘掉
    b_ids = [i for i in children_of(raw, btns) if i not in (a, r)]
    raw = set_children(raw, btns, b_ids)
    # 挂到 Image (1) 末尾
    i_ids = children_of(raw, img)
    raw = set_children(raw, img, i_ids + [a, r])
    raw = set_father(raw, a, img)
    raw = set_father(raw, r, img)
    # 锚定容器右上角
    raw = set_rect(raw, a, (1, 1), (1, 1), (1, 1), (BTN, BTN), (-INSET, -INSET))
    raw = set_rect(raw, r, (1, 1), (1, 1), (1, 1), (BTN, BTN), (-(BTN + 2 * INSET), -INSET))
    open(P, "w", encoding="utf-8", newline="").write(raw)
    print("  videoitem%-5s 全屏/移除 -> 挂到 Image (1)，锚点(1,1) pos(-4,-4)" % suf)

print()
print("完成")
