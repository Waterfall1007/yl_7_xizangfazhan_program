# -*- coding: utf-8 -*-
"""对比 design 裁切 与 prefab 合成图里每块文字的墨迹框，输出需要的微调位移。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
DESIGN = os.path.join(ROOT, r"tools\uivision\out\安全集成平台-人员定位@2x.png")
X0, Y0, X1, Y1 = 20, 900, 460, 1160
W, H = X1 - X0, Y1 - Y0

# 文字区域（设计坐标，用于定位搜索窗口）
BOXES = {
    "标题":  (55, 925, 160, 970),
    "标签1": (120, 1008, 220, 1036),
    "标签2": (300, 1008, 400, 1036),
    "76":    (125, 1048, 180, 1090),
    "人1":   (180, 1048, 210, 1090),
    "37":    (308, 1048, 365, 1090),
    "人2":   (362, 1048, 395, 1090),
}

design = Image.open(DESIGN).convert("RGB")
crop = design.crop((X0 * 2, Y0 * 2, X1 * 2, Y1 * 2)).resize((W, H), Image.LANCZOS)

P = lambda *a: os.path.join(ROOT, "Assets", "UI", *a)
NODES = [
    ((31.0, 967.1, 410.0, 180.0), "sprite", P("首页_slices", "底框1.png")),
    ((32.5, 923.0, 412.0, 41.0),  "sprite", P("首页_slices", "barHeader.png")),
    ((32.25, 919.5, 41.0, 43.0),  "sprite", P("安全集成平台_slices", "今日情况.png")),
    ((54.0, 1019.6, 64.0, 75.0),  "sprite", P("首页_slices", "今日入井人数.png")),
    ((232.8, 1019.6, 65.0, 72.0), "sprite", P("首页_slices", "当前下井人数.png")),
    ((69.5, 933.7, 160.0, 30.0),  "text", ("今日情况", 17, (255, 255, 255), 0)),
    ((130.0, 1013.8, 160.0, 30.0), "text", ("今日入井人数", 13, (255, 255, 255), 0)),
    ((313.6, 1013.8, 160.0, 30.0), "text", ("当前下井人数", 13, (255, 255, 255), 0)),
    ((134.6, 1057.5, 39.9, 30.0), "text", ("76", 30, (42, 241, 255), 2)),
    ((187.4, 1062.5, 17.4, 30.0), "text", ("人", 16, (255, 255, 255), 2)),
    ((317.8, 1057.5, 39.9, 30.0), "text", ("37", 30, (42, 241, 255), 2)),
    ((369.4, 1062.9, 17.4, 30.0), "text", ("人", 16, (255, 255, 255), 2)),
]
fpath = next(p for p in [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"] if os.path.exists(p))

mock = Image.new("RGB", (W, H), (0, 6, 24))
d = ImageDraw.Draw(mock, "RGBA")
spritemask = Image.new("L", (W, H), 0)
for (x, y, w, h), kind, extra in NODES:
    if kind == "sprite":
        im = Image.open(extra).convert("RGBA").resize((int(round(w)), int(round(h))), Image.LANCZOS)
        mock.paste(im, (int(round(x - X0)), int(round(y - Y0))), im)
    else:
        txt, fs, col, al = extra
        f = ImageFont.truetype(fpath, fs)
        tw = d.textlength(txt, font=f)
        bx, by = x - X0, y - Y0
        tx = bx + (w - tw) if al == 2 else bx + (w - tw) / 2 if al == 1 else bx
        d.text((tx, by + (h - fs) / 2 - 2), txt, font=f, fill=col + (255,))


def ink(img, box, thr=60):
    x0, y0, x1, y1 = box
    sub = np.asarray(img.crop((x0 - X0, y0 - Y0, x1 - X0, y1 - Y0)), dtype=np.int16)
    m = sub.sum(axis=2) > thr * 3
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)


print("%-6s %-26s %-26s %s" % ("item", "design(ink)", "mock(ink)", "dx,dy"))
for k, box in BOXES.items():
    a, b = ink(crop, box), ink(mock, box)
    if not a or not b:
        print(k, "miss", a, b)
        continue
    dx = (b[0] - a[0] + b[2] - a[2]) / 2
    dy = (b[1] - a[1] + b[3] - a[3]) / 2
    print("%-6s %-26s %-26s dx=%+.1f dy=%+.1f   size d=(%d,%d) m=(%d,%d)" % (
        k, a, b, dx, dy, a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1]))
