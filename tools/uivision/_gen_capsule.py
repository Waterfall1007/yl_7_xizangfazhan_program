"""Generate the small legend capsule (31x15 design px @2x) used by the video page.

The design shows a solid #0B8DFD pill with fully rounded ends; no such slice was
exported, so we synthesise it. Written into Assets/UI/安全集成平台_slices and given
a .meta by gen_meta.py / fix_sprite_metas.py afterwards.

Usage: python _gen_capsule.py
"""
from PIL import Image, ImageDraw

OUT = r"..\..\Assets\UI\安全集成平台_slices\图例胶囊.png"
W, H, SS = 62, 30, 8          # @2x pixels, supersampled 8x for clean edges
COLOR = (0x0B, 0x8D, 0xFD)

img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((0, 0, W * SS - 1, H * SS - 1), radius=H * SS // 2,
                    fill=COLOR + (255,))
img = img.resize((W, H), Image.LANCZOS)
img.save(OUT)
print("wrote", OUT, img.size)
