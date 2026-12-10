# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np
shot = Image.open(r'C:\Users\63554\.dsh\attachments\v1\objects\23\234b5881d497d67300310240970ad3d719b20cbe5ca8c4fedba4a10a7e9f9cfa').convert('RGB')
s = np.array(shot).astype(int)
blue = (s[...,2] - s[...,0] > 60) & (s[...,2] > 110)
h, w = blue.shape
best = (0, 0, 0, 0)
for y in range(60, 220):
    xs = np.where(blue[y, :140])[0]
    if len(xs) > 2:
        span = xs.max() - xs.min() + 1
        if span > best[0]:
            best = (span, y, xs.min(), xs.max())
print('六边形最宽行: 宽 %d @y=%d x %d..%d' % best)
# 纵向范围（x 限定在六边形区间）
x0, x1 = best[2], best[3]
rows = np.where(blue[:, x0:x1+1].any(axis=1))[0]
rows = rows[(rows > 60)]
print('六边形 y 范围: %d..%d 高 %d' % (rows.min(), rows.max(), rows.max()-rows.min()+1))
scale = 119 / 170.0
print('按环推算比例 %.3f → 六边形设计尺寸 = %.0f x %.0f  (设计稿 158 x 171)' % (scale, best[0]/scale, (rows.max()-rows.min()+1)/scale))
# 图例胶囊
cap = (s[...,2] - s[...,0] > 80) & (s[...,2] > 150)
ys, xs = np.where(cap[int(h*0.8):, :])
print('底部图例胶囊 bbox: x %d..%d y %d..%d' % (xs.min(), xs.max(), ys.min()+int(h*0.8), ys.max()+int(h*0.8)))
