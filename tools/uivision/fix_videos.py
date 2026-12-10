"""视频墙：换边框背景图 + 调尺寸/间距。

设计依据：
    边框切图 视频列表边框.png = 379x214（内容铺满，1:1 使用）
    框体 (2647.2, 148.2) 408x1011.3  ->  379 宽留 14.5 左右边距
    4 个 tile: 4x214 + 5 个间隔 = 1011.3  ->  间隔 31（含上下外边距）

现状问题：videoitem 的宽度是 172.6、高度是 0（videos 上的 VerticalLayoutGroup
的 ChildControlHeight=1 把高度按"首选项"压成 0 了），所以图块根本不成形。

改动：
    1. 4 个 videoitem 的 Image 换成 视频列表边框 贴图，尺寸 379x214
    2. 内部视频画面 Image (1) 按边框内部区域缩放（边长各内缩 12）
    3. videos 的 VerticalLayoutGroup：padding 14.5/31、spacing 31、
       ChildControlHeight=0、ForceExpandHeight=0，让 214 的高度生效
"""
import re
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
GUID = "ab2ec9a601b9d5f8e3152d7cd916fbe7"
TILE_W, TILE_H = 379.0, 214.0
PAD_H, PAD_V, SPACING = 14.5, 31.0, 31.0
INNER_INSET = 12.0

ITEMS = ["videos/videoitem", "videos/videoitem (1)",
         "videos/videoitem (2)", "videos/videoitem (3)"]
BASE = "Right/bg (1)/视频墙"


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse

# 1) 换贴图 + 尺寸
print("== videoitem 边框 + 尺寸 ==")
for it in ITEMS:
    node = f"{BASE}/{it}"
    print("  ", it)
    print("     ", [l.strip() for l in sh("tools/uivision/swap_sprite.py", P, "--node", node,
                                          "--guid", GUID, "--color", "FFFFFF", "--alpha", "1",
                                          "--raycast", "0").splitlines() if "sprite" in l or "colour" in l][:2])
    out = sh("tools/uivision/apply_rect.py", P, "--set", node,
             "--rect", f"2661.7,148.2,{TILE_W:g},{TILE_H:g}")
    print("     ", [l.strip() for l in out.splitlines() if "new=" in l][:1])
    # 内部画面
    inner = f"{node}/Image (1)"
    out = sh("tools/uivision/apply_rect.py", P, "--set", inner,
             "--rect", f"{2661.7 + INNER_INSET:g},{148.2 + INNER_INSET:g},"
                       f"{TILE_W - 2 * INNER_INSET:g},{TILE_H - 2 * INNER_INSET:g}")
    print("     ", [l.strip() for l in out.splitlines() if "new=" in l or "!!" in l][:1])

# 2) 布局组参数
print("== videos 布局组 ==")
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
    blk = re.sub(r"(m_Padding:\n)      m_Left: [\d.]+", r"\g<1>      m_Left: %g" % PAD_H, blk)
    blk = re.sub(r"      m_Right: [\d.]+", "      m_Right: %g" % PAD_H, blk)
    blk = re.sub(r"      m_Top: [\d.]+", "      m_Top: %g" % PAD_V, blk)
    blk = re.sub(r"      m_Bottom: [\d.]+", "      m_Bottom: %g" % PAD_V, blk)
    blk = re.sub(r"m_Spacing: [\d.]+", "m_Spacing: %g" % SPACING, blk)
    blk = re.sub(r"m_ChildControlHeight: \d", "m_ChildControlHeight: 0", blk)
    blk = re.sub(r"m_ChildForceExpandHeight: \d", "m_ChildForceExpandHeight: 0", blk)
    raw = raw[:st] + blk + raw[en:]
    print(f"   padding {PAD_H}/{PAD_V}, spacing {SPACING}, ChildControlHeight=0, ForceExpandHeight=0")
    break
open(P, "w", encoding="utf-8", newline="").write(raw)

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
