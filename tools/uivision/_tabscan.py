# -*- coding: utf-8 -*-
import numpy as np, os
from PIL import Image

for name, png in [('人员定位', '安全集成平台-人员定位@2x.png'), ('安全看板', '安全集成平台-安全看板@2x.png')]:
    p = os.path.join('tools', 'uivision', 'out', png)
    if not os.path.exists(p):
        print(name, 'missing', png); continue
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)
    Y = a.mean(axis=2)
    print('==', name, a.shape[1]/2, 'x', a.shape[0]/2)
    # scan columns 2140..2230 (design) for vertical bright strips
    for gx in range(2140, 2231, 4):
        col = Y[:, gx*2]
        idx = np.where(col > 120)[0]
        if len(idx) > 40:
            print('   x=%d bright ys %d..%d n=%d' % (gx, idx.min()//2, idx.max()//2, len(idx)))
