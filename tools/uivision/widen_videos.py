"""视频墙：把每个列表项（含其背景图）加宽，边距参照设计稿。

设计稿实测：
    框体 (2647.2, 148.2) 408 x 1011.3
    图块 379 宽（左右各留 14.5）、214 高、间距 31、第一块 top = 161（上 padding 12.8）
    行间空隙在设计图里是 376~407 / 622~653 / 868~900（31 高）

本次只改尺寸与位置，不动边框贴图（视频列表边框.png 仍是主图，稍后替换）。

列表项本体 = videoitem/Image (1)（视频画面），背景 = videoitem 自身的 Image。
两者关系按"背景略大、下方露一截"：左右上各 5、下方 9。
"""
import re
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
BASE = "Right/bg (1)/视频墙"
TILE_W, TILE_H = 379.0, 214.0
PAD_LR, PAD_TOP, PAD_BOTTOM = 14.5, 12.8, 45.5
SPACING = 31.0
INNER = (5.0, 5.0, 5.0, 9.0)          # left, top, right, bottom 露出量

ITEMS = ["videos/videoitem", "videos/videoitem (1)",
         "videos/videoitem (2)", "videos/videoitem (3)"]


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


# 1) 容器
print("== videos 容器 ==")
out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/videos",
         "--rect", f"{2647.2 + PAD_LR:g},{148.2:g},{TILE_W:g},1011.3")
print("  ", [l.strip() for l in out.splitlines() if "new=" in l][:1])

# 2) 图块
print("== videoitem 尺寸 ==")
for it in ITEMS:
    out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/{it}",
             "--rect", f"{2647.2 + PAD_LR:g},161,{TILE_W:g},{TILE_H:g}")
    print("  ", it.split('/')[-1], [l.strip() for l in out.splitlines() if "new=" in l][:1])
    # 3) 内部视频画面
    ix = 2647.2 + PAD_LR + INNER[0]
    iy = 161 + INNER[1]
    iw = TILE_W - INNER[0] - INNER[2]
    ih = TILE_H - INNER[1] - INNER[3]
    out = sh("tools/uivision/apply_rect.py", P, "--set", f"{BASE}/{it}/Image (1)",
             "--rect", f"{ix:g},{iy:g},{iw:g},{ih:g}")
    print("      Image(1)", [l.strip() for l in out.splitlines() if "new=" in l][:1])

# 4) 布局组参数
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
    blk = re.sub(r"(m_Padding:\n      m_Left: )[\d.]+", r"\g<1>%g" % PAD_LR, blk)
    blk = re.sub(r"(      m_Right: )[\d.]+", r"\g<1>%g" % PAD_LR, blk)
    blk = re.sub(r"(      m_Top: )[\d.]+", r"\g<1>%g" % PAD_TOP, blk)
    blk = re.sub(r"(      m_Bottom: )[\d.]+", r"\g<1>%g" % PAD_BOTTOM, blk)
    blk = re.sub(r"m_Spacing: [\d.]+", "m_Spacing: %g" % SPACING, blk)
    blk = re.sub(r"m_ChildControlHeight: \d", "m_ChildControlHeight: 0", blk)
    blk = re.sub(r"m_ChildForceExpandHeight: \d", "m_ChildForceExpandHeight: 0", blk)
    raw = raw[:st] + blk + raw[en:]
    print("   padding %g/%g/%g/%g, spacing %g, ChildControlHeight=0, ForceExpandHeight=0"
          % (PAD_LR, PAD_TOP, PAD_LR, PAD_BOTTOM, SPACING))
    break
open(P, "w", encoding="utf-8", newline="").write(raw)

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
