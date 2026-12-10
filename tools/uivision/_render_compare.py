# -*- coding: utf-8 -*-
"""Render 环境panel's tab bar as the prefab now defines it, next to 人员panel's
bar as the reference, both at the same scale."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 408, 47
BAR_ENV = r'Assets\UI\安全集成平台_slices\视频监控-井巷工程.png'
BAR_PER = r'Assets\UI\安全集成平台_slices\视频监控-设备列表.png'
F16 = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 16)
F22 = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 22)
COL = (209, 222, 239)


def bar(path, labels):
    im = Image.open(path).convert('RGB')
    d = ImageDraw.Draw(im)
    for txt, left in labels:
        d.text((left, H / 2 - 9), txt, font=F16, fill=COL)
    return im


env = bar(BAR_ENV, [(u'\u4e95\u5df7\u5de5\u7a0b', 65.0), (u'\u8bbe\u5907\u5217\u8868', 267.5)])
per = bar(BAR_PER, [(u'\u4e95\u5df7\u5de5\u7a0b', 65.0), (u'\u4eba\u5458\u5217\u8868', 267.5)])

S = 3
PAD = 34
out = Image.new('RGB', (W * S, (H * 2) * S + PAD * 2 + 14), (13, 17, 28))
d = ImageDraw.Draw(out)
d.text((8, 6), u'环境panel（改后）', font=F22, fill=(150, 200, 255))
out.paste(env.resize((W * S, H * S), Image.LANCZOS), (0, PAD))
d.text((8, PAD + H * S + 6), u'人员panel（参考）', font=F22, fill=(150, 200, 255))
out.paste(per.resize((W * S, H * S), Image.LANCZOS), (0, PAD * 2 + H * S + 14))
out.save(r'tools\uivision\out\env_vs_person.png')
print('ok', out.size)
