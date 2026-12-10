"""Generate the list's expand/collapse arrows to match the design exactly.

Design (from the SVG):
    down chevron  bbox (505.7, 186.9) 18.9 x 9.4   fill #00FFF2
    d = M524.593 186.861 L515.165 196.29 L505.736 186.861 Z      -> flat top, apex down

Both states share an 18.9x18.9 canvas so the RectTransform never changes size; the
down arrow occupies the middle 9.4 px, the right arrow the middle 9.4 px horizontally.
Exported at 2x (38x38) with 4x supersampling for clean edges.
"""
from PIL import Image, ImageDraw

OUT = "Assets/UI/资源数字化集成平台_slices"
COLOR = (0, 255, 242, 255)          # #00FFF2
CANVAS = 38                          # 2x of 18.9
S = 4                                # supersample
W, H = CANVAS * S, CANVAS * S

# down: width 38*S, height 19*S (9.4*2 -> 19), vertically centred
dw, dh = 38 * S, 19 * S
down = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(down).polygon(
    [(0, (H - dh) // 2), (dw - 1, (H - dh) // 2), (dw // 2, (H - dh) // 2 + dh - 1)],
    fill=COLOR)
down = down.resize((CANVAS, CANVAS), Image.LANCZOS)
down.save(f"{OUT}/列表箭头_下.png")

# right: width 19*S, height 38*S, horizontally centred
rw, rh = 19 * S, 38 * S
right = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(right).polygon(
    [((W - rw) // 2, 0), ((W - rw) // 2 + rw - 1, rh // 2), ((W - rw) // 2, rh - 1)],
    fill=COLOR)
right = right.resize((CANVAS, CANVAS), Image.LANCZOS)
right.save(f"{OUT}/列表箭头_右.png")

for f in ("列表箭头_下", "列表箭头_右"):
    im = Image.open(f"{OUT}/{f}.png").convert("RGBA")
    bbox = im.getbbox()
    print(f"{f}.png  {im.size}  alpha bbox={bbox}")
