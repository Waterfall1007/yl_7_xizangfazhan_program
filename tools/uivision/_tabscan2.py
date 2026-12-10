# -*- coding: utf-8 -*-
import numpy as np, os
from PIL import Image
a = np.asarray(Image.open(os.path.join('tools','uivision','out','安全集成平台-人员定位@2x.png')).convert('RGB'), dtype=np.int16)
Y = a.mean(axis=2)
# page bg sample
print('page bg px', a[int(1150*2), int(2300*2)])
for gy in range(400, 780, 10):
    row = []
    for gx in range(2150, 2215, 5):
        v = Y[gy*2, gx*2]
        row.append('%3d' % int(v))
    print('y=%4d ' % gy + ' '.join(row))
print('x:      ' + ' '.join('%3d' % gx for gx in range(2150, 2215, 5)))
