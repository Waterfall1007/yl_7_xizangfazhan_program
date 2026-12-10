# -*- coding: utf-8 -*-
"""Approximate 1:1 preview of the 实时状态统计 module after the layout pass."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = 'tools/uivision/out/stats_preview.png'
W, H = 410, 460
BG = (14, 26, 56)

GRAD = r'Assets/UI/安全集成平台_slices/环境监测/实时状态统计.png'
HEAD = r'Assets/UI/西藏发展-首页_slices/一级大标题 1.png'
CARD = r'Assets/UI/西藏发展-环境_slices/数量装饰@2x.png'

FONT = None
for cand in (r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\simsun.ttc'):
    if os.path.exists(cand):
        FONT = cand
        break
assert FONT, 'no CJK font'


def font(sz):
    return ImageFont.truetype(FONT, sz)


canvas = Image.new('RGBA', (W, H), BG + (255,))

grad = Image.open(GRAD).convert('RGBA').resize((W, H), Image.LANCZOS)
canvas.alpha_composite(grad)

d = ImageDraw.Draw(canvas)
d.text((W / 2 - 190, H / 2 - 200), '实时状态统计', font=font(20), fill=(255, 255, 255, 255), anchor='lm')

card_img = Image.open(CARD).convert('RGBA')
LABEL = (187, 213, 255, 255)

ROWS = [
    ([('设备总数', '0', '个'), ('在线设备', '0', '个'), ('离线设备', '0', '个')], 27, 126, 135, 15, 30, 13),
    ([('风速', '0', 'm/s'), ('一氧化碳', '0', 'ppm'), ('氧气', '0', '%'), ('风压', '0', 'kPa')],
     -110, 92, 98, 12, 22, 10),
]

for cards, cy, w, h, f_lab, f_dat, f_unit in ROWS:
    n = len(cards)
    for i, (label, val, unit) in enumerate(cards):
        cx = (i - (n - 1) / 2) * (w + (6 if n == 4 else 6))
        left = int(W / 2 + cx - w / 2)
        top = int(H / 2 - cy - h / 2)
        canvas.alpha_composite(card_img.resize((int(w), int(h)), Image.LANCZOS), (left, top))
        ccx, ccy = W / 2 + cx, H / 2 - cy
        d.text((ccx, ccy - 0.30 * h), label, font=font(f_lab), fill=LABEL, anchor='mm')
        d.text((ccx - 0.04 * w, ccy + 0.10 * h), val, font=font(f_dat), fill=(255, 255, 255, 255), anchor='mm')
        d.text((ccx + 0.30 * w, ccy + 0.26 * h), unit, font=font(f_unit), fill=LABEL, anchor='lm')

canvas.convert('RGB').save(OUT)
print('saved', OUT, canvas.size)
