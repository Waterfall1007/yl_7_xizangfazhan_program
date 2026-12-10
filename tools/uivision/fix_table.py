"""报警情况 表格重排（表头 / 表体 / 位置 / 高度 / 边距）。

设计稿实测（SVG + 背景条扫描）：
    表头底      (460.7, 794.4) 394x40   #E2F5FD @10%
    行底        (460.7, 834.4) 394x40   #2D73E1 @16%（隔行）
    表头文字 x  472.36 / 573.22 / 674.08 / 774.94   基线 819.42  fs16 白
    行文字      col1 x472.36 fs16;col2 x589.22 fs16;col3 x676.59 fs14;col4 x788.59 fs14 #FF1A1A
                基线 858.92 / 902.92 / 944.47  -> 行高约 42

做法：关掉表头和行模板上的 HorizontalLayoutGroup（它会覆盖手动坐标），
给两者各加一张纯色底图，然后按上面的数值摆文字与滚动区。
"""
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
TEMPLATE_IMG = "Left/bg/Image (1)"
HEAD = "Left/bg/报警情况/t (1)"
ROW = "Left/bg/报警情况/Scroll View/Viewport/Content/t (2)"
SCROLL = "Left/bg/报警情况/Scroll View"

# 表格几何
TX, TW = 460.7, 394.0
HEADER_Y, HEADER_H = 794.4, 40.0
BODY_Y, BODY_H = 834.4, 291.0
ROW_H = 40.0

HEADER_TEXT = [("监测类型", 472.36), ("报警事件", 573.22),
               ("报警时间", 674.08), ("处理状态", 774.94)]
HEADER_FIDS = ["4524975902713334782", "5490662963429128572",
               "6429393586476689348", "2477530984438612160"]

ROW_TEXT = [("监测类型", 472.36, "16", "FFFFFF", 20, 843.2),
            ("报警事件", 589.22, "16", "FFFFFF", 20, 843.2),
            ("报警时间", 676.59, "14", "FFFFFF", 28, 848.0),
            ("处理状态", 788.59, "14", "FF1A1A", 20, 843.2)]
ROW_FIDS = ["4668910857497324239", "790204431541943072",
            "2338731947541595704", "4849380529402456373"]


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


def rect(path, x, y, w, h):
    out = sh("tools/uivision/apply_rect.py", P, "--set", path, "--rect", f"{x:g},{y:g},{w:g},{h:g}")
    line = [l.strip() for l in out.splitlines() if "new=" in l or "!!" in l]
    print("   ", line[0][:96] if line else out.strip()[:70])


# 1) 关掉会覆盖坐标的布局组
import re
sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
from prefab_tree import parse

raw = open(P, encoding="utf-8", errors="replace").read()
for node in (HEAD, ROW):
    docs, gos, trs, rows, root = layout(P, 3096, 1204)
    docs2, _ = parse(P)
    go = trs[find(rows, node)[0]]["go"]
    for did, (cls, body) in docs2.items():
        if cls != "114" or "30649d3a" not in body:
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if not m or m.group(1) != go:
            continue
        st = raw.index("--- !u!114 &%s" % did)
        en = raw.find("--- !u!", st + 12)
        en = len(raw) if en < 0 else en
        nb, n = re.subn(r"^  m_Enabled: \d", "  m_Enabled: 0", raw[st:en], count=1, flags=re.M)
        raw = raw[:st] + nb + raw[en:]
        print(f"   HorizontalLayoutGroup off: {node.split('/')[-1]} (n={n})")
        break
open(P, "w", encoding="utf-8", newline="").write(raw)

# 2) 表头
print("== 表头 ==")
rect(HEAD, TX, HEADER_Y, TW, HEADER_H)
for name, x in HEADER_TEXT:
    out = sh("tools/uivision/set_text.py", P, "--node",
             HEADER_FIDS[[t for t, _ in HEADER_TEXT].index(name)],
             "--rect", f"{x:g},801.66,90,24", "--fs", "16", "--color", "FFFFFF", "--align", "3",
             "--text", name)
    print("   ", name, [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

# 3) 滚动区
print("== 滚动区 ==")
for n in (SCROLL, SCROLL + "/Viewport", SCROLL + "/Viewport/Content"):
    rect(n, TX, BODY_Y, TW, BODY_H)

# 4) 行模板
print("== 行模板 ==")
rect(ROW, TX, BODY_Y, TW, ROW_H)
for name, x, fs, col, h, top in ROW_TEXT:
    idx = [t for t, *_ in ROW_TEXT].index(name)
    out = sh("tools/uivision/set_text.py", P, "--node", ROW_FIDS[idx],
             "--rect", f"{x:g},{top:g},90,{h}", "--fs", fs, "--color", col, "--align", "3")
    print("   ", name, [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
