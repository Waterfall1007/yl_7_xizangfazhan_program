# -*- coding: utf-8 -*-
"""Two-state preview of 环境panel's tab bar: default vs after clicking 设备列表."""
from PIL import Image, ImageDraw, ImageFont

W, H = 408, 47
ENV_BAR = r'Assets\UI\安全集成平台_slices\视频监控-井巷工程.png'      # left half lit
DEV_BAR = r'Assets\UI\安全集成平台_slices\视频监控-设备列表.png'      # right half lit
F16 = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 16)
F20 = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
COL = (209, 222, 239)
LABELS = [(u'\u4e95\u5df7\u5de5\u7a0b', 65.0), (u'\u8bbe\u5907\u5217\u8868', 247.5)]


def render(path):
    im = Image.open(path).convert('RGB')
    d = ImageDraw.Draw(im)
    for txt, left in LABELS:
        d.text((left, H / 2 - 9), txt, font=F16, fill=COL)
    return im


S = 3
PAD = 30
rows = [(u'\u9ed8\u8ba4\uff08\u4e95\u5df7\u5de5\u7a0b\uff09', render(DEV_BAR)),
        (u'\u70b9\u300c\u8bbe\u5907\u5217\u8868\u300d\u540e', render(ENV_BAR))]
out = Image.new('RGB', (W * S, len(rows) * (H * S + PAD)), (13, 17, 28))
d = ImageDraw.Draw(out)
for i, (cap, im) in enumerate(rows):
    y = i * (H * S + PAD)
    d.text((8, y + 4), cap, font=F20, fill=(150, 200, 255))
    out.paste(im.resize((W * S, H * S), Image.LANCZOS), (0, y + PAD - 4))
out.save(r'tools\uivision\out\env_tab_states.png')
print('ok', out.size)
