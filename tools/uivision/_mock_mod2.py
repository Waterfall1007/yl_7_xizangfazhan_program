"""Geometry sanity check for module ② (设备数量统计 panel) of 视频监控.

Composites the panel slices at the rects written into 视频panel.prefab, draws an
approximation of the ring chart, and diffs against the design crop. Text pixels are
expected to differ (slices carry no text).

Usage: python _mock_mod2.py
"""
from PIL import Image, ImageDraw
import numpy as np

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
DESIGN = r"out\安全集成平台-视频监控@2x.png"
OUT = r"out\mod2_mock.png"
BG = (0x00, 0x06, 0x18)

W, H = 470, 420          # design-space crop: x 0..470, y 730..1150
X0, Y0 = 0, 730
S = 2

RING_CENTER = (323.0, 927.25)
RING_OUT, RING_IN = 85.0, 70.0


def paste(canvas, name, x, y, w, h):
    src = Image.open(f"{SLICES}\\{name}").convert("RGBA")
    tw, th = max(1, round(w * S)), max(1, round(h * S))
    src = src.resize((tw, th), Image.LANCZOS)
    canvas.alpha_composite(src, (round((x - X0) * S), round((y - Y0) * S)))


def sample_design(x, y):
    d = Image.open(DESIGN).convert("RGB")
    return d.getpixel((round(x * S), round(y * S)))


ring_color = sample_design(RING_CENTER[0] - (RING_OUT + RING_IN) / 2, RING_CENTER[1])
print("ring colour sampled from design:", ring_color)

mock = Image.new("RGBA", (W * S, H * S), BG + (255,))
paste(mock, "安全集成平台-视频监控-设备数量统计.png", 28.2, 785.5, 411, 340)
paste(mock, "barHeader.png", 28.2, 745, 412, 41)
paste(mock, "监控设备数量统计.png", 24, 740, 43, 41)
paste(mock, "接入总数.png", 45, 848.5, 158, 171)
paste(mock, "图例胶囊.png", 260, 1052.5, 31, 15)

d = ImageDraw.Draw(mock)
cx, cy = (RING_CENTER[0] - X0) * S, (RING_CENTER[1] - Y0) * S
d.ellipse([cx - RING_OUT * S, cy - RING_OUT * S, cx + RING_OUT * S, cy + RING_OUT * S],
          fill=ring_color + (255,))
d.ellipse([cx - RING_IN * S, cy - RING_IN * S, cx + RING_IN * S, cy + RING_IN * S],
          fill=BG + (255,))

design = Image.open(DESIGN).convert("RGB").crop((X0 * S, Y0 * S, (X0 + W) * S, (Y0 + H) * S))
m = np.asarray(mock.convert("RGB"), dtype=np.int16)
dd = np.asarray(design, dtype=np.int16)
diff = np.abs(m - dd).max(axis=2)
print(f"mean|diff|={np.abs(m-dd).mean():.2f}   pixels>32: {(diff>32).mean()*100:.2f}%")

heat = np.zeros((H * S, W * S, 3), dtype=np.uint8)
heat[..., 0] = np.clip(diff * 4, 0, 255)
strip = Image.new("RGB", (W * S * 3 + 20, H * S), (20, 20, 20))
strip.paste(design, (0, 0))
strip.paste(mock.convert("RGB"), (W * S + 10, 0))
strip.paste(Image.fromarray(heat), (W * S * 2 + 20, 0))
strip = strip.resize((strip.width // 2, strip.height // 2), Image.LANCZOS)
strip.save(OUT)
print("wrote", OUT)
