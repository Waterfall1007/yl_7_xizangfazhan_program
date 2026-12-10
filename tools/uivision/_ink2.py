# -*- coding: utf-8 -*-
import sys
from PIL import Image
def stats(p, box, sc=1.0):
    im = Image.open(p).convert('RGB').crop(box)
    W, H = im.size; px = im.load()
    ink = []
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if (c[0]+c[1]+c[2]) > 330:   # bright ink
                ink.append(c)
    if not ink:
        return None
    n = len(ink)
    mean = tuple(round(sum(c[i] for c in ink)/n) for i in range(3))
    # brightest 20% mean = glyph core
    ink.sort(key=lambda c: -(c[0]+c[1]+c[2]))
    core = ink[:max(1, n//5)]
    mc = tuple(round(sum(c[i] for c in core)/len(core)) for i in range(3))
    return n, mean, mc
S = r'C:\Users\63554\.dsh\attachments\v1\objects\8a\8adff972aab08a0d224e377e69f645a8a0ae9c7f6d3f794d6ef3dd4647981ed5'
D = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
# screenshot: child row text area (x48..130, y74..87), parent text (x40..105, y18..36)
print('shot child text ', stats(S, (48, 72, 132, 90)))
print('shot parent text', stats(S, (34, 16, 105, 38)))
# design @2x: child rows text around design x 150..330, y 200..215 -> crop @2x
print('design child    ', stats(D, (300, 396, 660, 430)))
print('design parent   ', stats(D, (330, 340, 470, 380)))
