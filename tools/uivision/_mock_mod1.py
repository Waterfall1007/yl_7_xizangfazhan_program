"""Quick geometry sanity check for the 视频监控 left column (module ①).

Composites the slices at the rects written into 视频panel.prefab over the page
background, then diffs against the design crop. Text pixels are expected to differ
(slices carry no text), so only structural mismatch shows up as broad red areas.

Usage: python _mock_mod1.py
"""
from PIL import Image
import numpy as np

SLICES = r"..\..\Assets\UI\安全集成平台_slices"
DESIGN = r"out\安全集成平台-视频监控@2x.png"
OUT = r"out\mod1_mock.png"
BG = (0x00, 0x06, 0x18)

W, H = 470, 700          # design-space crop: x 0..470, y 90..790
X0, Y0 = 0, 90
S = 2                    # design png is @2x


def paste(canvas, name, x, y, w, h):
    src = Image.open(f"{SLICES}\\{name}").convert("RGBA")
    tw, th = max(1, round(w * S)), max(1, round(h * S))
    src = src.resize((tw, th), Image.LANCZOS)
    canvas.alpha_composite(src, (round((x - X0) * S), round((y - Y0) * S)))


mock = Image.new("RGBA", (W * S, H * S), BG + (255,))
paste(mock, "视频监控-设备列表.png", 29.2, 123.3, 408, 47)
paste(mock, "安全集成平台-视频监控-列表框.png", 28.2, 177.2, 410, 550.2)
paste(mock, "井巷选择框_选中.png", 63.9, 201.4, 19.1, 19.1)
paste(mock, "井巷箭头_下.png", 95, 207, 18.9, 9.4)

design = Image.open(DESIGN).convert("RGB").crop((X0 * S, Y0 * S, (X0 + W) * S, (Y0 + H) * S))
m = np.asarray(mock.convert("RGB"), dtype=np.int16)
d = np.asarray(design, dtype=np.int16)
diff = np.abs(m - d).max(axis=2)
print(f"mean|diff|={np.abs(m-d).mean():.2f}   pixels>32: {(diff>32).mean()*100:.2f}%")

heat = np.zeros((H * S, W * S, 3), dtype=np.uint8)
heat[..., 0] = np.clip(diff * 4, 0, 255)
strip = Image.new("RGB", (W * S * 3 + 20, H * S), (20, 20, 20))
strip.paste(design, (0, 0))
strip.paste(mock.convert("RGB"), (W * S + 10, 0))
strip.paste(Image.fromarray(heat), (W * S * 2 + 20, 0))
strip = strip.resize((strip.width // 2, strip.height // 2), Image.LANCZOS)
strip.save(OUT)
print("wrote", OUT)
