# -*- coding: utf-8 -*-
"""合成 prefab 的今日情况模块，按元素对比 design 与合成图的墨迹框，输出需微调的位移。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
DESIGN = os.path.join(ROOT, r"tools\uivision\out\安全集成平台-人员定位@2x.png")
X0, Y0, X1, Y1 = 20, 900, 460, 1160
W, H = X1 - X0, Y1 - Y0

P = lambda *a: os.path.join(ROOT, "Assets", "UI", *a)

# (名字, 设计绝对矩形 x,y,w,h, 类型, 附加)  —— 与 prefab 当前值一致
NODES = [
    ("底框",  (31.0, 967.1, 410.0, 180.0), "sprite", P("首页_slices", "底框1.png")),
    ("表头",  (32.5, 923.0, 412.0, 41.0),  "sprite", P("首页_slices", "barHeader.png")),
    ("图标",  (32.25, 919.5, 41.0, 43.0),  "sprite", P("安全集成平台_slices", "今日情况.png")),
    ("插画1", (54.0, 1019.6, 64.0, 75.0),  "sprite", P("首页_slices", "今日入井人数.png")),
    ("插画2", (232.8, 1019.6, 65.0, 72.0), "sprite", P("首页_slices", "当前下井人数.png")),
    ("标题",  (69.5, 933.7, 160.0, 30.0),  "text", ("今日情况", 17, 0)),
    ("标签1", (130.0, 1013.8, 160.0, 30.0), "text", ("今日入井人数", 13, 0)),
    ("标签2", (313.6, 1013.8, 160.0, 30.0), "text", ("当前下井人数", 13, 0)),
    ("76",    (134.6, 1057.5, 39.9, 30.0), "text", ("76", 30, 2)),
    ("人1",   (187.4, 1062.5, 17.4, 30.0), "text", ("人", 16, 2)),
    ("37",    (317.8, 1057.5, 39.9, 30.0), "text", ("37", 30, 2)),
    ("人2",   (369.4, 1062.9, 17.4, 30.0), "text", ("人", 16, 2)),
]

BOXES = {
    "插画1": (40, 1000, 128, 1092, 150),
    "插画2": (215, 1000, 310, 1092, 150),
    "标签1": (128, 1012, 210, 1034, 300),
    "标签2": (310, 1012, 395, 1034, 300),
    "76":   (128, 1045, 182, 1092, 300),
    "人1":  (182, 1045, 212, 1092, 300),
    "37":   (310, 1045, 365, 1092, 300),
    "人2":  (365, 1045, 395, 1092, 300),
    "标题": (78, 928, 155, 970, 300),
}

fpath = next(p for p in [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"] if os.path.exists(p))
design = Image.open(DESIGN).convert("RGB")
crop = design.crop((X0 * 2, Y0 * 2, X1 * 2, Y1 * 2)).resize((W, H), Image.LANCZOS)

mock = Image.new("RGB", (W, H), (0, 6, 24))
d = ImageDraw.Draw(mock, "RGBA")
for name, (x, y, w, h), kind, extra in NODES:
    if kind == "sprite":
        im = Image.open(extra).convert("RGBA").resize((int(round(w)), int(round(h))), Image.LANCZOS)
        mock.paste(im, (int(round(x - X0)), int(round(y - Y0))), im)
    else:
        txt, fs, al = extra
        f = ImageFont.truetype(fpath, fs)
        tw = d.textlength(txt, font=f)
        bx, by = x - X0, y - Y0
        col = (42, 241, 255) if txt in ("76", "37") else (255, 255, 255)
        tx = bx + (w - tw) if al == 2 else bx
        d.text((tx, by + (h - fs) / 2 - 2), txt, font=f, fill=col + (255,))


def ink(img, box):
    x0, y0, x1, y1, thr = box
    sub = np.asarray(img.crop((x0 - X0, y0 - Y0, x1 - X0, y1 - Y0)), dtype=np.int16)
    m = sub.sum(axis=2) > thr
    ys, xs = np.nonzero(m)
    if not len(xs):
        return None
    return (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)


print("%-6s %-34s %-34s %s" % ("item", "design ink", "mock ink", "delta"))
for k, box in BOXES.items():
    a, b = ink(crop, box), ink(mock, box)
    if not a or not b:
        print("%-6s miss %s %s" % (k, a, b))
        continue
    dx = ((b[0] - a[0]) + (b[2] - a[2])) / 2
    dy = ((b[1] - a[1]) + (b[3] - a[3])) / 2
    print("%-6s x%6.1f..%6.1f y%6.1f..%6.1f  x%6.1f..%6.1f y%6.1f..%6.1f  dx=%+.1f dy=%+.1f dw=%+.1f dh=%+.1f" % (
        k, a[0], a[2], a[1], a[3], b[0], b[2], b[1], b[3], dx, dy,
        (b[2] - b[0]) - (a[2] - a[0]), (b[3] - b[1]) - (a[3] - a[1])))
