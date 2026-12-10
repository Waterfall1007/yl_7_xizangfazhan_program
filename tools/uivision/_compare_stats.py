# -*- coding: utf-8 -*-
"""Side-by-side: design crop vs rendered prefab module."""
from PIL import Image, ImageDraw, ImageFont

DESIGN = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
RENDER = r'tools\uivision\out\stats_render.png'
OUT = r'tools\uivision\out\stats_vs_design.png'

d = Image.open(DESIGN).convert('RGB')
# 1x module box (29.5,638.5)-(431,1144.5) -> 2x
crop = d.crop((59, 1277, 862, 2289))
crop = crop.resize((410, int(crop.height * 410 / crop.width)), Image.LANCZOS)

r = Image.open(RENDER).convert('RGB')

h = max(crop.height, r.height) + 30
canvas = Image.new('RGB', (crop.width + r.width + 24, h), (14, 14, 16))
canvas.paste(crop, (0, 30))
canvas.paste(r, (crop.width + 24, 30))

dr = ImageDraw.Draw(canvas)
f = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 18)
dr.text((6, 6), '设计稿（2x 缩放）', font=f, fill=(255, 255, 255))
dr.text((crop.width + 30, 6), 'prefab 当前（%dx%d）' % r.size, font=f, fill=(120, 255, 160))
canvas.save(OUT)
print('saved', OUT, canvas.size)
