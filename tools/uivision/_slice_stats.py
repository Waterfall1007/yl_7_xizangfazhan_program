# -*- coding: utf-8 -*-
r"""打印切图的尺寸/透明度/不透明包围盒，判断它是不是「整块面板底图」还是「小图标」。"""
import io
import os
import sys

from PIL import Image

paths = sys.argv[1:]
for p in paths:
    if not os.path.isfile(p):
        print('%-46s  缺失' % os.path.basename(p))
        continue
    im = Image.open(p).convert('RGBA')
    w, h = im.size
    a = im.split()[3]
    px = list(a.getdata())
    n = len(px)
    mean = sum(px) / float(n)
    vis = sum(1 for v in px if v > 8) / float(n)
    bbox = a.getbbox()
    # 平均色（只看可见像素）
    rgb = im.convert('RGB')
    tot = [0, 0, 0]
    cnt = 0
    data = im.getdata()
    for i in range(0, n, max(1, n // 20000)):
        r, g, b, al = data[i]
        if al > 8:
            tot[0] += r
            tot[1] += g
            tot[2] += b
            cnt += 1
    avg = tuple(int(v / cnt) for v in tot) if cnt else (0, 0, 0)
    print('%-46s %4dx%-4d alpha均值%5.1f 可见%5.1f%% bbox=%s 均色%s' % (
        os.path.basename(p), w, h, mean, vis * 100, bbox, avg))
