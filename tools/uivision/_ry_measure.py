# -*- coding: utf-8 -*-
import os, sys
from PIL import Image
import numpy as np
OUT = os.path.join('tools','uivision','out')
d = Image.open(os.path.join(OUT,'安全集成平台-人员定位@2x.png')).convert('RGB')
a = np.asarray(d, dtype=np.int16)
Y = a.mean(axis=2)

def bbox(x0,y0,x1,y1, thr):
    sub = Y[int(y0*2):int(y1*2), int(x0*2):int(x1*2)]
    m = sub > thr
    if not m.any():
        return None, 0
    ys, xs = np.where(m)
    return (x0 + xs.min()/2, y0 + ys.min()/2, x0 + xs.max()/2, y0 + ys.max()/2), m.sum()

for name, box, thr in [
    ('收起 tab', (2130,480,2205,700), 110),
    ('指南针', (2380,990,2560,1140), 110),
    ('监测监控 btn', (2095,1010,2225,1090), 110),
    ('通信联络 btn', (2240,1010,2420,1090), 110),
]:
    bb, n = bbox(*box, thr)
    if bb:
        print('%-14s x %.1f..%.1f  y %.1f..%.1f   w=%.1f h=%.1f  px=%d'
              % (name, bb[0], bb[2], bb[1], bb[3], bb[2]-bb[0], bb[3]-bb[1], n))
    else:
        print('%-14s none above thr %d' % (name, thr))
