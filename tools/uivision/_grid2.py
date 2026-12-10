# -*- coding: utf-8 -*-
"""Crop any design @2x png with a labelled 10px grid. usage: _grid2.py PNG Z x0 y0 x1 y1 out [nogrid]"""
import os, sys
from PIL import Image, ImageDraw
OUT = os.path.join('tools', 'uivision', 'out')
png = sys.argv[1]
if not os.path.isabs(png):
    png = os.path.join(OUT, png)
Z = float(sys.argv[2])
x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]
out = sys.argv[7]
nogrid = len(sys.argv) > 8 and sys.argv[8] == 'nogrid'
d = Image.open(png).convert('RGB')
# images may be @2x (2x design) or already design-size
scale = d.width / 3096.0
c = d.crop((int(x0*scale), int(y0*scale), int(x1*scale), int(y1*scale)))
c = c.resize((int(c.width*Z/scale), int(c.height*Z/scale)), Image.LANCZOS)
dr = ImageDraw.Draw(c)
if not nogrid:
    step = 10
    for gx in range(int(x0//step*step), int(x1)+step, step):
        px = (gx-x0)*Z
        if 0 <= px < c.width:
            major = gx % 50 == 0
            dr.line([(px,0),(px,c.height)], fill=(255,0,0) if major else (90,0,0), width=1)
            if major: dr.text((px+2, 2), str(gx), fill=(255,255,0))
    for gy in range(int(y0//step*step), int(y1)+step, step):
        py = (gy-y0)*Z
        if 0 <= py < c.height:
            major = gy % 50 == 0
            dr.line([(0,py),(c.width,py)], fill=(255,0,0) if major else (90,0,0), width=1)
            if major: dr.text((2, py+1), str(gy), fill=(255,255,0))
p = os.path.join(OUT, out)
c.save(p)
print('wrote', p, c.size)
