# -*- coding: utf-8 -*-
"""Crop design @2x with a labelled 10px grid so positions can be read off."""
import os, sys
from PIL import Image, ImageDraw

OUT = os.path.join('tools', 'uivision', 'out')
d = Image.open(os.path.join(OUT, '安全集成平台-人员定位@2x.png')).convert('RGB')
box = [float(v) for v in sys.argv[2:6]]
x0, y0, x1, y1 = box
Z = float(sys.argv[1])
c = d.crop((int(x0*2), int(y0*2), int(x1*2), int(y1*2)))
c = c.resize((int(c.width*Z/2), int(c.height*Z/2)), Image.LANCZOS)
dr = ImageDraw.Draw(c)
step = 10
for gx in range(int(x0//step*step), int(x1)+step, step):
    px = (gx-x0)*Z
    if px < 0 or px >= c.width: continue
    major = gx % 50 == 0
    dr.line([(px,0),(px,c.height)], fill=(255,0,0) if major else (90,0,0), width=1)
    if major:
        dr.text((px+2, 2), str(gx), fill=(255,255,0))
for gy in range(int(y0//step*step), int(y1)+step, step):
    py = (gy-y0)*Z
    if py < 0 or py >= c.height: continue
    major = gy % 50 == 0
    dr.line([(0,py),(c.width,py)], fill=(255,0,0) if major else (90,0,0), width=1)
    if major:
        dr.text((2, py+1), str(gy), fill=(255,255,0))
p = os.path.join(OUT, sys.argv[6] if len(sys.argv) > 6 else 'ry_grid.png')
c.save(p)
print('wrote', p, c.size, 'box', box)

