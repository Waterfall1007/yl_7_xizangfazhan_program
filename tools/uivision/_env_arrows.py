# -*- coding: utf-8 -*-
from PIL import Image
files = [r'Assets\UI\安全集成平台_slices\井巷箭头_下.png', r'Assets\UI\安全集成平台_slices\井巷箭头_右.png',
         r'Assets\UI\资源数字化集成平台_slices\列表箭头_下.png', r'Assets\UI\西藏发展-视频监控_slices\可恨的小三角细节.png']
sheet = Image.new('RGB', (4*110, 110), (10, 30, 60))
for i, f in enumerate(files):
    im = Image.open(f).convert('RGBA')
    bg = Image.new('RGBA', im.size, (10, 30, 60, 255)); bg.alpha_composite(im)
    t = bg.convert('RGB').resize((100, max(20, int(100*im.size[1]/im.size[0]))), Image.LANCZOS)
    sheet.paste(t, (i*110+5, 5))
out = r'tools\uivision\out\env_arrows.png'
sheet.save(out); print('wrote', out)
