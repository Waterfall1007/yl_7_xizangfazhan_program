"""Rebuild the 报警实时监测 items on a sane hierarchy.

Each item node is a zero-size shell anchored at (0,0) of its parent, so every child's
anchoredPosition is measured from a moving point — absolute placement never sticks. The
arc images additionally carry a DOTween spin (endValueV3.z = -360).

Fix: give each item a real rect at the design's item area, then re-place its three
children relative to that container (containers first, children second — the order
matters because a child's stored position is computed against the parent's rect).
"""
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
BASE = "Left/bg/报警实时监测/data/GameObject (1)"

# name -> container rect, ring rect, value rect, label rect  (design units, top-down)
ITEMS = {
    "人员定位": ((537.0, 466.0, 100.0, 110.0), (537.0, 466.0, 75.0, 75.0),
                 (570.2, 489.4, 80.0, 28.0), (546.8, 551.5, 90.0, 20.0)),
    "一氧化碳": ((683.0, 468.5, 100.0, 110.0), (683.0, 468.5, 75.0, 75.0),
                 (716.5, 491.8, 80.0, 28.0), (693.2, 553.9, 90.0, 20.0)),
    "二氧化氮": ((537.0, 593.5, 100.0, 110.0), (537.0, 593.5, 75.0, 75.0),
                 (570.2, 616.6, 80.0, 28.0), (546.8, 676.3, 90.0, 20.0)),
    "风速": ((683.5, 593.0, 100.0, 110.0), (683.5, 593.0, 75.0, 75.0),
             (716.5, 616.6, 80.0, 28.0), (707.2, 676.3, 90.0, 20.0)),
}

# child names differ per item (the label node kept an old name "视频监控" for some)
LABEL_NODE = {
    "人员定位": "人员定位", "一氧化碳": "视频监控",
    "二氧化氮": "视频监控", "风速": "风速",
}
VALUE_NODE = "报警总数 (2)"


def sh(*a):
    r = subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def rect_cmd(path, rect):
    rc, out = sh("tools/uivision/apply_rect.py", P, "--set", path, "--rect", rect)
    line = [l.strip() for l in out.splitlines() if "new=" in l or "!!" in l]
    print(f"    {path.split('/')[-1]:<18} {line[0][:88] if line else out.strip()[:60]}")


# 1) containers
print("== 容器 ==")
for name, (box, ring, val, lab) in ITEMS.items():
    rect_cmd(f"{BASE}/{name}", "%g,%g,%g,%g" % box)

# 2) rings (children of the container, now that it has a real rect)
print("== 圆环/装饰 ==")
for name, (box, ring, val, lab) in ITEMS.items():
    rect_cmd(f"{BASE}/{name}/Image (1)", "%g,%g,%g,%g" % ring)

# 3) labels, then values (label node is the value's parent)
print("== 名称 ==")
for name, (box, ring, val, lab) in ITEMS.items():
    ln = LABEL_NODE[name]
    ok, out = sh("tools/uivision/set_text.py", P, "--node",
                 "1720853681121055767" if name == "人员定位" else
                 ("3515204445545670604" if name == "一氧化碳" else
                  ("4735193161072821391" if name == "二氧化氮" else "8846325225392754290")),
                 "--rect", "%g,%g,%g,%g" % lab, "--fs", "14", "--color", "C6D8EA", "--align", "3")
    print(f"    {name:<8}", [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

print("== 数值 ==")
for name, (box, ring, val, lab) in ITEMS.items():
    ok, out = sh("tools/uivision/set_text.py", P, "--node",
                 "5202749920837820244" if name == "人员定位" else
                 ("5063727196620201889" if name == "一氧化碳" else
                  ("3223022137459513573" if name == "二氧化氮" else "7482617795760426981")),
                 "--rect", "%g,%g,%g,%g" % val, "--fs", "18", "--color", "FFFFFF", "--align", "3")
    print(f"    {name:<8}", [l.strip() for l in out.splitlines() if "rect ->" in l][:1])

rc, out = sh("tools/uivision/check_prefab.py", P)
print(out.strip().splitlines()[-1])
