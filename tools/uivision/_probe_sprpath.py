# -*- coding: utf-8 -*-
import io
import os
import re

from PIL import Image

GUID2PATH = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.png.meta'):
            p = os.path.join(root, f[:-5])
            try:
                g = re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)
                GUID2PATH[g] = p
            except Exception:
                pass

for g in ('164002c1b518c5046893db19b872bcdc', 'e07fb9fb4bb814841988125e36b2195b',
          '4b03f25e542e8084e8aafe5efc3621e9', '4ea658d45ff6ef7439456a0dcfe214ee',
          'c8cb9b41644193546a5a232382cd712e'):
    p = GUID2PATH.get(g)
    if not p:
        print(g, 'MISSING')
        continue
    im = Image.open(p).convert('RGBA')
    px = list(im.getdata())
    a = sum(q[3] for q in px) / len(px)
    rgb = [sum(q[i] for q in px) / len(px) for i in range(3)]
    print(g, p, im.size, 'alpha %.0f rgb' % a, [round(v) for v in rgb])
