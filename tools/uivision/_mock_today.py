# -*- coding: utf-8 -*-
"""今日情况模块校验图：把 prefab 当前几何/贴图/文字合成，与设计稿裁切并排 + 差异热力图。

文字按 Unity legacy Text 的墨迹偏移约定落位：ink_top = rect_top + 0.3875*fs
（该系数由本面板 tab 文字的「设计 top≈ vs 实际矩形」标定）。
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
DESIGN = os.path.join(ROOT, r"tools\uivision\out\安全集成平台-人员定位@2x.png")
OUT = os.path.join(ROOT, r"tools\uivision\out\today_mock.png")
X0, Y0, X1, Y1 = 20, 900, 460, 1160
W, H = X1 - X0, Y1 - Y0
K = 0.3875

S = lambda *a: os.path.join(ROOT, "Assets", "UI", "首页_slices", *a)
N = lambda *a: os.path.join(ROOT, "Assets", "UI", "安全集成平台_slices", *a)

SPRITES = [
    ("底框",  (31.0, 967.1, 410.0, 180.0), S("底框1.png")),
    ("表头",  (32.5, 923.0, 412.0, 41.0),  S("barHeader.png")),
    ("图标",  (32.25, 919.5, 41.0, 43.0),  N("今日情况.png")),
    ("插画1", (54.4, 1007.8, 64.0, 75.0),  S("今日入井人数.png")),
    ("插画2", (233.2, 1011.0, 65.0, 72.0), S("当前下井人数.png")),
]

# (文本, fs, rect_top, 目标墨迹左沿)
TEXTS = [
    ("今日情况",   16, 932.70, 69.0,  (255, 255, 255)),
    ("今日入井人数", 12, 1014.55, 130.5, (255, 255, 255)),
    ("当前下井人数", 12, 1014.55, 313.5, (255, 255, 255)),
    ("76",       32, 1043.70, 135.0, (42, 241, 255)),
    ("人",        16, 1059.50, 188.0, (255, 255, 255)),
    ("37",       32, 1043.70, 318.0, (42, 241, 255)),
    ("人",        16, 1060.00, 370.0, (255, 255, 255)),
]

fpath = next(p for p in [r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\msyh.ttc"] if os.path.exists(p))
design = Image.open(DESIGN).convert("RGB")
crop = design.crop((X0 * 2, Y0 * 2, X1 * 2, Y1 * 2)).resize((W, H), Image.LANCZOS)

mock = Image.new("RGB", (W, H), (0, 6, 24))
for name, (x, y, w, h), p in SPRITES:
    im = Image.open(p).convert("RGBA").resize((int(round(w)), int(round(h))), Image.LANCZOS)
    mock.paste(im, (int(round(x - X0)), int(round(y - Y0))), im)

d = ImageDraw.Draw(mock, "RGBA")
for txt, fs, rtop, ink_left, col in TEXTS:
    f = ImageFont.truetype(fpath, fs)
    ink_top = rtop + K * fs
    l, tp, r, b = d.textbbox((0, 0), txt, font=f)
    d.text((ink_left - X0 - l, ink_top - Y0 - tp), txt, font=f, fill=col + (255,))

a = np.asarray(mock, dtype=np.int16)
b = np.asarray(crop, dtype=np.int16)
diff = np.abs(a - b).mean(axis=2)
heat = np.zeros((H, W, 3), dtype=np.uint8)
heat[:, :, 0] = np.clip(diff * 3, 0, 255).astype(np.uint8)

pad = 10
out = Image.new("RGB", (W * 3 + pad * 4, H + 40), (18, 18, 18))
out.paste(crop, (pad, 30))
out.paste(mock, (pad * 2 + W, 30))
out.paste(Image.fromarray(heat), (pad * 3 + W * 2, 30))
od = ImageDraw.Draw(out)
for i, t in enumerate(["DESIGN", "PREFAB COMPOSITE", "DIFF"]):
    od.text((pad * (i + 1) + W * i, 8), t, fill=(255, 255, 255))
out.save(OUT)
print("mean|diff| =", round(float(diff.mean()), 2), " >32 =", round(float((diff > 32).mean() * 100), 2), "%")
print("saved", OUT)
