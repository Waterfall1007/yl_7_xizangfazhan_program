# -*- coding: utf-8 -*-
"""从设计稿里直接抠出「普通摄像头」圆环，做成 340x340 的 RGBA 贴图（设计稿 2 倍）。

设计稿 @2x 里环的外接矩形是 (238, 842.25) 170x170 → @2x 就是 (476, 1684.5) 340x340。
用几何遮罩只保留环带（外径 169.5、内径 138.5），其余透明，
这样贴到面板上不会带出一块底色（设计稿环内部有一层淡蓝色发光）。
"""
import io
import os
import re
import uuid

from PIL import Image
import numpy as np

DES = r'tools\uivision\out\安全集成平台-视频监控@2x.png'
OUT_DIR = r'Assets\UI\安全集成平台_slices'
OUT_NAME = '环-普通摄像头.png'
META_TEMPLATE = os.path.join(OUT_DIR, '图例胶囊.png.meta')

x0, y0, w, h = 476, 1684, 340, 340

im = Image.open(DES).convert('RGB')
crop = im.crop((x0, y0, x0 + w, y0 + h))
a = np.array(crop).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]

# 几何遮罩：只保留环带（@2x 半径 外 169.5 / 内 138.5）
yy, xx = np.mgrid[0:h, 0:w]
dist = np.sqrt((xx - (w / 2.0 - 0.5)) ** 2 + (yy - (h / 2.0 - 0.5)) ** 2)
outer, inner = 169.5, 138.5
band = np.clip(np.minimum(outer - dist, dist - inner) + 0.5, 0.0, 1.0)
# 颜色置信度：环带内基本为 1，避免把面板底色带出来
conf = np.clip((B - R - 20.0) / 70.0, 0.0, 1.0)
alpha = band * np.maximum(conf, band * 0.0 + 0.0) * 255.0
# 环带内即使颜色偏暗也保留（设计稿环上有暗部），只在环带外全透明
alpha = np.where(band > 0, band * 255.0, 0.0)

out = np.dstack([a[..., 0], a[..., 1], a[..., 2], alpha]).astype(np.uint8)
img = Image.fromarray(out, 'RGBA')

os.makedirs(OUT_DIR, exist_ok=True)
dst = os.path.join(OUT_DIR, OUT_NAME)
img.save(dst)
print('saved', dst, img.size)

al = out[..., 3]
print('alpha>128 像素 %d (%.1f%%)' % ((al > 128).sum(), (al > 128).mean() * 100))
row = al[h // 2]
print('中心行 alpha 采样:', [int(row[i]) for i in range(0, w, 20)])

tpl = io.open(META_TEMPLATE, encoding='utf-8').read()
new_guid = uuid.uuid4().hex
meta = re.sub(r'^guid: [0-9a-f]{32}$', 'guid: ' + new_guid, tpl, count=1, flags=re.M)
io.open(dst + '.meta', 'w', encoding='utf-8', newline='\n').write(meta)
print('meta guid', new_guid)
