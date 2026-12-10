# -*- coding: utf-8 -*-
from PIL import Image
import os
files = [r'Assets\UI\西藏发展-视频主体_slices\图钉默认.png', r'Assets\happyResources\Picture\数字安环\btn_17_1@2x.png',
         r'Assets\happyResources\Picture\人员定位\未选中或者是显示.png', r'Assets\happyResources\Picture\人员定位\选中或者是显示.png']
ims = []
for f in files:
    im = Image.open(f).convert('RGBA')
    print(f, im.size)
    bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
    bg.alpha_composite(im)
    ims.append(bg.resize((96, 96)))
sheet = Image.new('RGBA', (96 * len(ims) + 10 * (len(ims) - 1), 96), (255, 255, 255, 255))
for i, im in enumerate(ims):
    sheet.paste(im, (i * 106, 0))
out = r'tools\uivision\out\env_sprites.png'
sheet.convert('RGB').save(out)
print('wrote', out)
