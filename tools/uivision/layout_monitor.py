"""Lay out 报警实时监测 as the design's 2x2 grid and drop the extra 视频监控 item.

Design (SVG baselines, converted to rect tops with the same rule used elsewhere):
    value fs18, 28-tall rect  -> top = baseline - 20.5
    label fs14, 20-tall rect  -> top = baseline - 15.0

    item        value baseline      label baseline
    人员定位    (570.2, 509.9)      (546.8, 566.5)
    一氧化碳    (716.5, 512.3)      (693.2, 568.9)
    二氧化氮    (570.2, 637.1)      (546.8, 691.3)
    风速        (716.5, 637.1)      (707.2, 691.3)

Each item's label node is the PARENT of its value node, so labels are moved first and
values second — otherwise the values inherit the parent's shift and land wrong.
"""
import re
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
MOD = "Left/bg/报警实时监测/data/GameObject (1)"

# (item node, label fid, label x, label baseline, value fid, value x, value baseline)
ITEMS = [
    ("人员定位", "1720853681121055767", 546.8, 566.5, "5202749920837820244", 570.2, 509.9),
    ("一氧化碳", "3515204445545670604", 693.2, 568.9, "5063727196620201889", 716.5, 512.3),
    ("二氧化氮", "4735193161072821391", 546.8, 691.3, "3223022137459513573", 570.2, 637.1),
    ("风速", "907" , 707.2, 691.3, "", 716.5, 637.1),
]
# the last entry's fids are filled in below from the text dump
ITEMS[3] = ("风速", "8846325225392754290", 707.2, 691.3, "7482617795760426981", 716.5, 637.1)


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


# 1) hide the extra item
raw = open(P, encoding="utf-8", errors="replace").read()
st = raw.find("m_Name: 视频监控")
# locate the GameObject of data/GameObject (1)/视频监控 through the layout parser instead
sys.path.insert(0, "tools/uivision")
from apply_rect import layout, find

docs, gos, trs, rows, root = layout(P, 3096, 1204)
hits = find(rows, MOD + "/视频监控")
if hits:
    go = trs[hits[0]]["go"]
    st = raw.index("--- !u!1 &%s" % go)
    en = raw.find("--- !u!", st + 12)
    en = len(raw) if en < 0 else en
    nb, n = re.subn(r"^  m_IsActive: \d", "  m_IsActive: 0", raw[st:en], count=1, flags=re.M)
    raw = raw[:st] + nb + raw[en:]
    open(P, "w", encoding="utf-8", newline="").write(raw)
    print(f"视频监控 -> m_IsActive 0 (n={n})")
else:
    print("!! 视频监控 node not found")

# 2) labels first (they are the parents of the values)
for name, lfid, lx, lbase, vfid, vx, vbase in ITEMS:
    lt = lbase - 15.0
    rc, out = sh("tools/uivision/set_text.py", P, "--node", lfid,
                 "--rect", f"{lx},{lt},90,20", "--fs", "14", "--color", "C6D8EA", "--align", "3")
    print(f"  {name} 名称 -> ({lx},{lt}) fs14", [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

# 3) values second, now that the parents sit in place
for name, lfid, lx, lbase, vfid, vx, vbase in ITEMS:
    vt = vbase - 20.5
    rc, out = sh("tools/uivision/set_text.py", P, "--node", vfid,
                 "--rect", f"{vx},{vt},80,28", "--fs", "18", "--color", "FFFFFF", "--align", "3")
    print(f"  {name} 数值 -> ({vx},{vt}) fs18", [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

# 4) the 正常 / 报警 legend row
for fid, x in (("8957874893233827208", 514.9), ("5089292232051178394", 588.0)):
    rc, out = sh("tools/uivision/set_text.py", P, "--node", fid,
                 "--rect", f"{x},427.7,60,16", "--fs", "12", "--color", "BFD6EC", "--align", "3")
    print(f"  legend {fid} -> ({x},427.7) fs12", [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

rc, out = sh("tools/uivision/check_prefab.py", P)
print(out.strip().splitlines()[-1])
