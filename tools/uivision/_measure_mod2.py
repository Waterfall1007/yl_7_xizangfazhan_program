"""Measure the 设备数量统计 module (module ②) regions straight from the design PNG."""
from PIL import Image
import numpy as np

DESIGN = r"out\安全集成平台-视频监控@2x.png"
S = 2
img = Image.open(DESIGN).convert("RGB")
a = np.asarray(img, dtype=np.int16)


def bbox(x0, y0, x1, y1, thr=100, ch=2):
    """bbox of pixels whose blue channel exceeds thr, in design coords."""
    win = a[y0 * S:y1 * S, x0 * S:x1 * S, ch]
    ys, xs = np.where(win > thr)
    if len(xs) == 0:
        return None
    return (x0 + xs.min() / S, y0 + ys.min() / S,
            x0 + (xs.max() + 1) / S, y0 + (ys.max() + 1) / S)


def show(label, box):
    if box is None:
        print(f"{label:22s} none")
        return
    x0, y0, x1, y1 = box
    print(f"{label:22s} x {x0:7.1f} .. {x1:7.1f}  (w {x1 - x0:6.1f})"
          f"   y {y0:7.1f} .. {y1:7.1f}  (h {y1 - y0:6.1f})")


print("== module 2 regions (design space) ==")
show("header strip", bbox(0, 725, 470, 790, thr=45))
show("panel bg (light px)", bbox(0, 780, 470, 1140, thr=26))
show("module icon", bbox(15, 725, 70, 785, thr=90))
show("hexagon deco", bbox(30, 830, 220, 1040, thr=90))
show("donut ring", bbox(225, 820, 430, 1040, thr=110))
show("legend pill", bbox(240, 1040, 300, 1080, thr=110))

# text ink bboxes (white-ish)
print("\n== text ink (min channel > 150) ==")
w = a.min(axis=2)
for label, (x0, y0, x1, y1) in {
    "设备数量统计 title": (60, 745, 200, 785),
    "81": (90, 880, 145, 945),
    "个": (145, 895, 175, 940),
    "接入总数": (90, 930, 175, 965),
    "普通摄像头": (295, 1040, 420, 1080),
}.items():
    win = w[y0 * S:y1 * S, x0 * S:x1 * S]
    ys, xs = np.where(win > 150)
    if len(xs) == 0:
        print(f"{label:22s} none")
        continue
    print(f"{label:22s} x {x0 + xs.min() / S:7.1f} .. {x0 + (xs.max() + 1) / S:7.1f}"
          f"   top {y0 + ys.min() / S:7.1f}  h {(ys.max() + 1 - ys.min()) / S:5.1f}")

# pill colour
px = a[int(1058 * S), int(270 * S)]
print(f"\nlegend pill colour at (270,1058): {tuple(int(v) for v in px)}")
px = a[int(920 * S), int(320 * S)]
print(f"donut stroke colour at (320,920):  {tuple(int(v) for v in px)}")
