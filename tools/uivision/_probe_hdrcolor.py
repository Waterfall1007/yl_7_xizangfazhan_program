# -*- coding: utf-8 -*-
from PIL import Image

SRC = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
im = Image.open(SRC).convert('RGB')
print(im.size)


def mean(x0, y0, x1, y1):
    c = im.crop((x0, y0, x1, y1))
    px = list(c.getdata())
    n = len(px)
    return [round(sum(p[i] for p in px) / n) for i in range(3)]


# module 2 (middle) header band, 2x coords: title bar ~y 896..970, header ~y 994..1070
print('hdr band  ', mean(120, 1000, 200, 1060))
print('hdr band2 ', mean(700, 1000, 800, 1060))
print('row below ', mean(120, 1090, 200, 1150))
print('row below2', mean(120, 1160, 200, 1220))
print('frame bg  ', mean(120, 1300, 200, 1400))
print('grid line ', mean(60, 1500, 860, 1510))
