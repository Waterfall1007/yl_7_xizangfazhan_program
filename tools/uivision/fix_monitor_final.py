"""报警实时监测 收尾：
1) 四个统计项往下挪，跟顶部图例拉开距离（设计稿 y=466 起，正好在图例下方 20px）。
2) 图例文字始终不显示 —— 换掉字体也没用，说明不是字体问题。改用「克隆一个确认可用的
   文字节点」的方式重建：把 `人员定位` 那个能正常显示的名称文字克隆到图例位置，
   再把旧的图例文字隐藏。

顺序：容器 -> 装饰 -> 名称 -> 数值（子节点按父节点当前 rect 计算坐标）。
"""
import re
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
BASE = "Left/bg/报警实时监测/data/GameObject (1)"
LEGEND = "Left/bg/报警实时监测/data/GameObject"
DX, DY = 10.0, 0.0            # 只保留水平居中；纵向回到设计稿（图例下方 20px）

ITEMS = [
    ("人员定位", "1720853681121055767", "5202749920837820244"),
    ("一氧化碳", "3515204445545670604", "5063727196620201889"),
    ("二氧化氮", "4735193161072821391", "3223022137459513573"),
    ("风速", "8846325225392754290", "7482617795760426981"),
]
RING = {"人员定位": (537.0, 466.0), "一氧化碳": (683.0, 468.5),
        "二氧化氮": (537.0, 593.5), "风速": (683.5, 593.0)}
LABEL = {"人员定位": (546.8, 551.5), "一氧化碳": (693.2, 553.9),
         "二氧化氮": (546.8, 676.3), "风速": (707.2, 676.3)}
VALUE = {"人员定位": (570.2, 489.4), "一氧化碳": (716.5, 491.8),
         "二氧化氮": (570.2, 616.6), "风速": (716.5, 616.6)}


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return (r.stdout or "") + (r.stderr or "")


def rect(path, x, y, w, h):
    out = sh("tools/uivision/apply_rect.py", P, "--set", path, "--rect",
             f"{x + DX:g},{y + DY:g},{w:g},{h:g}")
    line = [l.strip() for l in out.splitlines() if "new=" in l or "!!" in l]
    print("   ", line[0][:94] if line else out.strip()[:70])


print("== 容器 ==")
for name, *_ in ITEMS:
    x, y = RING[name]
    rect(f"{BASE}/{name}", x, y, 75, 75)
print("== 装饰（同心）==")
for name, *_ in ITEMS:
    x, y = RING[name]
    rect(f"{BASE}/{name}/Image (1)", x, y, 75, 75)
print("== 名称 ==")
for name, lfid, vfid in ITEMS:
    x, y = LABEL[name]
    out = sh("tools/uivision/set_text.py", P, "--node", lfid,
             "--rect", f"{x + DX:g},{y + DY:g},90,20", "--fs", "14", "--color", "C6D8EA", "--align", "3")
    print("   ", name, [l.strip() for l in out.splitlines() if "rect ->" in l][:1])
print("== 数值 ==")
for name, lfid, vfid in ITEMS:
    x, y = VALUE[name]
    out = sh("tools/uivision/set_text.py", P, "--node", vfid,
             "--rect", f"{x + DX:g},{y + DY:g},80,28", "--fs", "18", "--color", "FFFFFF", "--align", "3")
    print("   ", name, [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

# ---- 重建图例文字：克隆一个确认能显示的文字节点 ----
print("== 图例文字（克隆可用的文字节点）==")
TEMPLATE = f"{BASE}/人员定位/人员定位"       # 能正常显示「人员定位」的那个 Text
for holder, txt, x in (("正常", "正常", 512.0), ("报警", "报警", 584.0)):
    rc = sh("tools/uivision/clone_node.py", P, "--template", TEMPLATE,
            "--parent", f"{LEGEND}/{holder}", "--name", "图例文字", "--index", "1", "--raycast", "0")
    print("   ", holder, "clone:", [l.strip() for l in rc.splitlines() if "new node" in l][:1] or rc.strip()[:80])
    out = sh("tools/uivision/set_text.py", P, "--node", "", "--help")  # 占位，避免空调用
    # 克隆出来的是新的 fileID，用路径改文字
    out = sh("tools/uivision/set_text.py", P, "--set-node", f"{LEGEND}/{holder}/图例文字",
             "--rect", f"{x},428,60,18", "--fs", "14", "--color", "BFD6EC", "--align", "3",
             "--text", txt)
    print("      ", [l.strip() for l in out.splitlines() if "rect ->" in l or "text" in l][:2])

# ---- 隐藏旧的图例文字 ----
raw = open(P, encoding="utf-8", errors="replace").read()
sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find
docs, gos, trs, rows, root = layout(P, 3096, 1204)
for holder in ("正常", "报警"):
    try:
        tfid = find(rows, f"{LEGEND}/{holder}/Text (Legacy)")[0]
    except IndexError:
        continue
    go = trs[tfid]["go"]
    st = raw.index("--- !u!1 &%s" % go)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    nb, n = re.subn(r"^  m_IsActive: \d", "  m_IsActive: 0", raw[st:en], count=1, flags=re.M)
    raw = raw[:st] + nb + raw[en:]
    print(f"   旧图例文字 {holder} -> m_IsActive 0 (n={n})")
open(P, "w", encoding="utf-8", newline="").write(raw)

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
