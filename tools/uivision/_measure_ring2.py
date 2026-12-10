# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

des = Image.open(r'tools\uivision\out\安全集成平台-视频监控@2x.png').convert('RGB')
a = np.array(des.crop((476, 1684, 816, 2024))).astype(int)
ring = (a[...,2] - a[...,0] > 60) & (a[...,2] > 120)
# 环顶部中列：看有没有缺口
col = ring[:, 170]
print('设计稿 中列 x=170 前 40 行:', ''.join('#' if v else '.' for v in col[:40]))
print('设计稿 中列 x=170 后 40 行:', ''.join('#' if v else '.' for v in col[-40:]))
row = ring[170, :]
print('设计稿 中行 y=170 左 60:', ''.join('#' if v else '.' for v in row[:60]))
print('设计稿 中行 y=170 右 60:', ''.join('#' if v else '.' for v in row[-60:]))

shot = Image.open(r'C:\Users\63554\.dsh\attachments\v1\objects\23\234b5881d497d67300310240970ad3d719b20cbe5ca8c4fedba4a10a7e9f9cfa').convert('RGB')
s = np.array(shot).astype(int)
blue = (s[...,2] - s[...,0] > 80) & (s[...,2] > 140)
h, w = blue.shape
# 找环：在右半区做行扫描，取最宽的行
best = None
for y in range(60, h):
    xs = np.where(blue[y, w//2:])[0]
    if len(xs) > 2:
        span = xs.max() - xs.min() + 1
        if best is None or span > best[0]:
            best = (span, y, xs.min() + w//2, xs.max() + w//2)
print('截图 环最宽行: 宽 %d @y=%d  x %d..%d' % best)
span, y0, xl, xr = best
ys = [y for y in range(h) if blue[y, xl:xr+1].any()]
# 环的纵向范围（只看该 x 区间）
colblue = blue[:, xl:xr+1].any(axis=1)
yy = np.where(colblue)[0]
print('截图 环所在 x 区间的 y 范围: %d..%d' % (yy.min(), yy.max()))
# 六边形：左半区
leftblue = blue.copy(); leftblue[:, w//2:] = False
ys5, xs5 = np.where(leftblue)
print('截图 左半区 bbox: x %d..%d y %d..%d' % (xs5.min(), xs5.max(), ys5.min(), ys5.max()))
