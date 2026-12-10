"""Generate the 井巷 tree chevron from the design's vector geometry.

Design (SVG, absolute):
    bbox (86.0, 179.4) 18.9 x 9.4   fill #00FFF2
    d = M ... (flat top, apex down)   -> the expanded state
A right-pointing variant is generated for the collapsed state, sharing the same centres
so the RectTransform never has to change size when the state flips.

Exported at 2x with 4x supersampling: 38x19 (down) and 19x38 (right).
"""
from PIL import Image, ImageDraw

OUT = "Assets/UI/安全集成平台_slices"
C = (0x00, 0xFF, 0xF2, 255)
S = 4


def down() -> Image.Image:
    w2, h2 = 38, 19                      # 2x of 18.9 x 9.4
    W, H = w2 * S, h2 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(0, 0), (W - 1, 0), (W // 2, H - 1)], fill=C)
    return im.resize((w2, h2), Image.LANCZOS)


def right() -> Image.Image:
    w2, h2 = 19, 38
    W, H = w2 * S, h2 * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon([(0, 0), (W - 1, H // 2), (0, H - 1)], fill=C)
    return im.resize((w2, h2), Image.LANCZOS)


down().save(f"{OUT}/井巷箭头_下.png")
right().save(f"{OUT}/井巷箭头_右.png")
for n in ("井巷箭头_下", "井巷箭头_右"):
    im = Image.open(f"{OUT}/{n}.png")
    print(f"{n}.png {im.size} bbox={im.getbbox()}")
