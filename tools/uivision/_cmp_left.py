# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
M = Image.open(r'tools\uivision\out\env_mock.png')
box = (0, 110, 940, 1320)
mc = M.crop(box)
dc = Image.open(r'tools\uivision\out\design_left.png').convert('RGB')
W = mc.width + dc.width + 10
H = max(mc.height, dc.height) + 26
out = Image.new('RGB', (W, H), (20, 20, 20))
out.paste(mc.convert('RGB'), (0, 26))
out.paste(dc, (mc.width + 10, 26))
d = ImageDraw.Draw(out)
try:
    f = ImageFont.truetype('msyh.ttc', 20)
except Exception:
    f = ImageFont.load_default()
d.text((6, 3), 'MOCK', fill=(255, 255, 0), font=f)
d.text((mc.width + 16, 3), 'DESIGN', fill=(255, 255, 0), font=f)
out.save(r'tools\uivision\out\cmp_left.png')
print('wrote', out.size)
