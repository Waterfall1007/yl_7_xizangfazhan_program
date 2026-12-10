"""Final pass on 报警实时监测's four items.

Three problems from the running build:

1. The rotating arc's centre must sit on the ring's centre. The item container itself
   carries an Image (that IS the ring), so its rect must be the ring's rect — otherwise
   the Image stretches and its centre drifts away from the arc's. Container = 75x75 for
   every item, same rect as the arc.

2. The four items looked bottom-heavy and slightly left of centre. The design puts the
   ring group (537..758, 466..668) in a 452.5..862.8 x 392.2..732.2 module, which is 10
   units left and 5 low of dead centre; the group is shifted by (+10, -5) so it reads as
   centred.

3. Values/labels move with the group by the same delta.

Order: containers -> arcs -> labels -> values (a child keeps the position it was given
for its parent's rect at that moment).
"""
import subprocess
import sys

P = "Assets/UIPerfabs/安全看板.prefab"
BASE = "Left/bg/报警实时监测/data/GameObject (1)"
DX, DY = 10.0, 0.0

# name, label node id, value node id, ring rect, label rect, value rect
ITEMS = [
    ("人员定位", "1720853681121055767", "5202749920837820244"),
    ("一氧化碳", "3515204445545670604", "5063727196620201889"),
    ("二氧化氮", "4735193161072821391", "3223022137459513573"),
    ("风速", "8846325225392754290", "7482617795760426981"),
]
# design rects before the group shift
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
    out = sh("tools/uivision/apply_rect.py", P, "--set", path, "--rect", f"{x + DX:g},{y + DY:g},{w:g},{h:g}")
    line = [l.strip() for l in out.splitlines() if "new=" in l or "!!" in l]
    print("   ", line[0][:92] if line else out.strip()[:70])


print("== 容器（= 圆环，75×75，圆形）==")
for name, *_ in ITEMS:
    x, y = RING[name]
    rect(f"{BASE}/{name}", x, y, 75, 75)

print("== 旋转装饰（与圆环同心）==")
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

print()
print(sh("tools/uivision/check_prefab.py", P).strip().splitlines()[-1])
