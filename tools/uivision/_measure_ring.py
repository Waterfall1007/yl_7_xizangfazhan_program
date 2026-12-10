# -*- coding: utf-8 -*-
from PIL import Image
import numpy as np

# 1) 设计稿里环的顶部有没有缺口
des = Image.open(r'tools\uivision\out\安全集成平台-视频监控@2x.png').convert('RGB')
a = np.array(des.crop((476, 1684, 816, 2024))).astype(int)   # 环 bbox @2x
R, G, B = a[...,0], a[...,1], a[...,2]
ring = (B - R > 60) & (B > 120)
ys, xs = np.where(ring)
print('设计稿环 bbox: x %d..%d y %d..%d  (%dx%d)' % (xs.min(), xs.max(), ys.min(), ys.max(), xs.max()-xs.min()+1, ys.max()-ys.min()+1))
# 顶部一行（y = ys.min()+3）看横向是否有洞
row = ring[ys.min()+3]
holes = np.where(~row[xs.min():xs.max()+1])[0]
print('顶部扫描行空洞数:', len(holes), '位置(相对):', holes[:20].tolist())

# 2) 用户截图里环与六边形的尺寸
shot = Image.open(r'C:\Users\63554\.dsh\attachments\v1\objects\23\234b5881d497d67300310240970ad3d719b20cbe5ca8c4fedba4a10a7e9f9cfa').convert('RGB')
s = np.array(shot).astype(int)
print('截图尺寸', shot.size)
R2, G2, B2 = s[...,0], s[...,1], s[...,2]
blue = (B2 - R2 > 80) & (B2 > 140)
ys2, xs2 = np.where(blue)
print('亮蓝像素 bbox: x %d..%d y %d..%d' % (xs2.min(), xs2.max(), ys2.min(), ys2.max()))
# 环：取右半区
right = blue.copy(); right[:, :shot.size[0]//2] = False
ys3, xs3 = np.where(right)
print('右侧(环) bbox: x %d..%d y %d..%d  宽 %d 高 %d' % (xs3.min(), xs3.max(), ys3.min(), ys3.max(), xs3.max()-xs3.min()+1, ys3.max()-ys3.min()+1))
left = blue.copy(); left[:, shot.size[0]//2:] = False
ys4, xs4 = np.where(left)
print('左侧(六边形) bbox: x %d..%d y %d..%d  宽 %d 高 %d' % (xs4.min(), xs4.max(), ys4.min(), ys4.max(), xs4.max()-xs4.min()+1, ys4.max()-ys4.min()+1))
print('环/六边形 宽度比 = %.2f （设计稿 170/158 = 1.08）' % ((xs3.max()-xs3.min()+1)/(xs4.max()-xs4.min()+1)))
