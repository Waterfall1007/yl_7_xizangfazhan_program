"""视频墙：列表项比边框小几像素 + 垂直居中且上下左右等距。

当前（用户已调好边框尺寸）：
    框体底 x 2647.2~3055.2 (408 宽)  y 148.2~1159.5 (1011.3 高)
    videoitem 377 x 213（边框背景）
    Image (1) 377 x 213  ← 和背景一样大，边框露不出来

目标：
    1. 列表项（Image (1)）= 背景各边内缩 4px -> 369 x 205，四周都露出 4px 边框
    2. 4 项在框体内垂直居中，且「项间距 = 项与上下边框的距离」：
       间隙 g = (1011.3 - 4*213) / 5 = 31.86
       第一项 top = 148.2 + 31.86 = 180.06
    3. 容器水平居中：左右各留 (408 - 377)/2 = 15.5
"""
import re
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
BASE = "Right/bg (1)/视频墙"
BOX_X, BOX_Y, BOX_W, BOX_H = 2647.2, 148.2, 408.0, 1011.3
ITEM_W, ITEM_H = 377.0, 213.0
INSET = 4.0
N = 4

GAP = (BOX_H - N * ITEM_H) / (N + 1)          # 上下 + 项间统一间隙
SIDE = (BOX_W - ITEM_W) / 2                    # 左右边距

ITEMS = ["videos/videoitem", "videos/videoitem (1)",
         "videos/videoitem (2)", "videos/videoitem (3)"]


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


print("计算：")
print("  间隙 g = (%.1f - %d×%.0f) / %d = %.2f" % (BOX_H, N, ITEM_H, N + 1, GAP))
print("  左右边距 = (%.0f - %.0f)/2 = %.1f" % (BOX_W, ITEM_W, SIDE))
print("  第一项 top = %.1f + %.2f = %.2f" % (BOX_Y, GAP, BOX_Y + GAP))
print("  列表项尺寸 = %.0f×%.0f（各边内缩 %.0f）" % (ITEM_W - 2 * INSET, ITEM_H - 2 * INSET, INSET))
print()

# 1) 容器
print("== videos 容器 ==")
out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/videos",
         "--rect", f"{BOX_X + SIDE:g},{BOX_Y:g},{ITEM_W:g},{BOX_H:g}")
print("  ", [l.strip() for l in out.splitlines() if "new=" in l][:1])

# 2) 每个列表项：背景保持 377x213，画面内缩 4
print("== 列表项 ==")
y = BOX_Y + GAP
for it in ITEMS:
    out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/{it}",
             "--rect", f"{BOX_X + SIDE:g},{y:g},{ITEM_W:g},{ITEM_H:g}")
    print("  ", it.split("/")[-1], [l.strip() for l in out.splitlines() if "new=" in l][:1])
    out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/{it}/Image (1)",
             "--rect", f"{BOX_X + SIDE + INSET:g},{y + INSET:g},"
                       f"{ITEM_W - 2 * INSET:g},{ITEM_H - 2 * INSET:g}")
    print("      Image(1)", [l.strip() for l in out.splitlines() if "new=" in l][:1])
    y += ITEM_H + GAP

# 3) 布局组：上下 padding = spacing = GAP，左右 0
print("== videos 布局组 ==")
sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse
raw = open(P, encoding="utf-8", errors="replace").read()
docs, gos, trs, rows, root = layout(P, 3096, 1204)
docs2, _ = parse(P)
go = trs[find(rows, f"{BASE}/videos")[0]]["go"]
for did, (cls, body) in docs2.items():
    if cls != "114" or "59f81469" not in body:
        continue
    m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
    if not m or m.group(1) != go:
        continue
    st = raw.index("--- !u!114 &%s" % did)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    blk = raw[st:en]
    blk = re.sub(r"(m_Padding:\n      m_Left: )[\d.]+", r"\g<1>0", blk)
    blk = re.sub(r"(      m_Right: )[\d.]+", r"\g<1>0", blk)
    blk = re.sub(r"(      m_Top: )[\d.]+", r"\g<1>%.2f" % GAP, blk)
    blk = re.sub(r"(      m_Bottom: )[\d.]+", r"\g<1>%.2f" % GAP, blk)
    blk = re.sub(r"m_Spacing: [\d.]+", "m_Spacing: %.2f" % GAP, blk)
    blk = re.sub(r"m_ChildAlignment: \d", "m_ChildAlignment: 1", blk)   # UpperCenter
    blk = re.sub(r"m_ChildControlHeight: \d", "m_ChildControlHeight: 0", blk)
    blk = re.sub(r"m_ChildForceExpandHeight: \d", "m_ChildForceExpandHeight: 0", blk)
    raw = raw[:st] + blk + raw[en:]
    print("   padding 左右 0 / 上下 %.2f, spacing %.2f, alignment=1" % (GAP, GAP))
    break
open(P, "w", encoding="utf-8", newline="").write(raw)

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
