"""Generate the 井巷 list checkbox art from the design's vector geometry.

Measured from the design PNG (2x render of the SVG), the box is:
    19.1 x 19.1 px   border #54B9FF (~2px)   fill #00397F
    checked state adds a centred 6 x 6 px #1DCCFF square

Exported at 2x (38x38) with 4x supersampling so the border stays crisp.
"""
from PIL import Image, ImageDraw

OUT = "Assets/UI/安全集成平台_slices"
SIZE = 38                     # 2x of 19.1
S = 4
W = H = SIZE * S
BORDER = (0x54, 0xB9, 0xFF, 255)
FILL = (0x00, 0x39, 0x7F, 255)
DOT = (0x1D, 0xCC, 0xFF, 255)

b_px = int(round(2 * S))      # 2 px border at 1x


def box(with_dot: bool) -> Image.Image:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], fill=BORDER)                       # border
    d.rectangle([b_px, b_px, W - 1 - b_px, H - 1 - b_px], fill=FILL)     # inner fill
    if with_dot:
        # centre 6x6 at 1x -> 12x12 at 2x -> 48x48 at 4x
        s_px = int(round(6 * 2 * S))
        cx, cy = W // 2, H // 2
        d.rectangle([cx - s_px // 2, cy - s_px // 2,
                     cx + s_px // 2 - 1, cy + s_px // 2 - 1], fill=DOT)
    return im.resize((SIZE, SIZE), Image.LANCZOS)


box(False).save(f"{OUT}/井巷选择框.png")
box(True).save(f"{OUT}/井巷选择框_选中.png")

for name in ("井巷选择框", "井巷选择框_选中"):
    im = Image.open(f"{OUT}/{name}.png")
    print(f"{name}.png  {im.size}  bbox={im.getbbox()}  centre={im.getpixel((19, 19))}")
