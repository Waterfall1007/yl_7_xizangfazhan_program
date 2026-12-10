# -*- coding: utf-8 -*-
from PIL import Image
D = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
im = Image.open(D).convert('RGB')
print('size', im.size, 'scale', im.size[0]/3096.0)
sc = im.size[0]/3096.0
px = im.load()
def bbox(cond, x0, y0, x1, y1):
    xs = []; ys = []
    for y in range(int(y0*sc), int(y1*sc)):
        for x in range(int(x0*sc), int(x1*sc)):
            if cond(px[x, y]):
                xs.append(x); ys.append(y)
    if not xs: return None
    return (round(min(xs)/sc,1), round(min(ys)/sc,1), round((max(xs)-min(xs)+1)/sc,1), round((max(ys)-min(ys)+1)/sc,1))
cyan = lambda c: c[2] > 150 and c[1] > 140 and c[0] < 140 and (c[1] - c[0]) > 40
white = lambda c: min(c) > 200
print('parent row cyan arrow', bbox(cyan, 60, 175, 160, 205))
print('parent row white txt ', bbox(white, 60, 175, 240, 205))
print('child1 white txt     ', bbox(white, 60, 215, 400, 240))
print('checkbox col cyan     ', bbox(cyan, 50, 175, 120, 205))
# row pitch via white text bands in x 150..400
prof = []
for y in range(int(200*sc), int(560*sc)):
    n = sum(1 for x in range(int(150*sc), int(400*sc)) if white(px[x, y]))
    prof.append(n)
bands = []; inb = False
for i, n in enumerate(prof):
    y = 200 + i/sc
    if n >= 3 and not inb: st = y; inb = True
    elif n < 3 and inb: bands.append((round(st,1), round(y,1))); inb = False
print('text bands (design y):', bands[:12])
