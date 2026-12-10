# -*- coding: utf-8 -*-
import os, glob
from PIL import Image
keys = ['三角', '箭', '展开', '收起', 'xia', 'sanjiao', 'arrow', 'Arrow', 'jiantou', 'zhankai', 'shousuo', '下拉', '上行', '下行']
hits = []
for p in glob.glob('Assets/**/*.png', recursive=True):
    n = os.path.basename(p)
    if any(k in n for k in keys):
        try:
            im = Image.open(p)
            hits.append((p, im.size))
        except Exception:
            pass
for h in hits[:40]:
    print(h)
print('total', len(hits))
