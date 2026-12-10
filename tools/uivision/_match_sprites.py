# -*- coding: utf-8 -*-
"""Locate the module's sprites inside the 2x design export via FFT correlation."""
import os
import numpy as np
from PIL import Image

DESIGN = r'tools\uivision\out\安全集成平台-环境监测-设备列表@2x.png'
SLICES = r'Assets\UI\安全集成平台_slices'
SPRITES = ['barHeader.png', '视频监控.png', '视频监控_a.png', '离线.png',
           '摄像头底部光环.png', '接入总数.png']

# search window in design coords (2x)
X0, Y0, X1, Y1 = 0, 1150, 950, 2400

design = Image.open(DESIGN).convert('RGB')
region = design.crop((X0, Y0, X1, Y1))
reg = np.asarray(region, dtype=np.float64).mean(axis=2)
reg = reg - reg.mean()

H, W = reg.shape
F = np.fft.rfft2(reg)


def match(name):
    im = Image.open(os.path.join(SLICES, name)).convert('RGBA')
    t = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    a = np.asarray(t, dtype=np.float64)
    alpha = a[:, :, 3] / 255.0
    lum = a[:, :, :3].mean(axis=2)
    lum = np.where(alpha > 0.4, lum, 0.0)
    m = alpha > 0.4
    if m.sum() < 20:
        return None
    tmpl = lum.copy()
    tmpl[~m] = 0.0
    tmpl = tmpl - tmpl[m].mean()
    tmpl[~m] = 0.0
    th, tw = tmpl.shape
    T = np.fft.rfft2(tmpl, s=(H, W))
    corr = np.fft.irfft2(F * np.conj(T), s=(H, W))
    # normalise by template energy
    score = corr / (np.sqrt((tmpl ** 2).sum()) + 1e-9)
    idx = int(np.argmax(score))
    py, px = divmod(idx, W)
    py = (py + th // 2) % H
    px = (px + tw // 2) % W
    return {'name': name, 'cx2': px + X0, 'cy2': py + Y0,
            'w': tw, 'h': th, 'score': float(score.max())}


for s in SPRITES:
    r = match(s)
    if not r:
        print(s, 'skip')
        continue
    print('%-16s design2x(%4d,%4d)  1x-centre(%.1f, %.1f)  1x-size(%d,%d)  score=%.1f' % (
        s, r['cx2'], r['cy2'], r['cx2'] / 2.0, r['cy2'] / 2.0,
        r['w'] // 2, r['h'] // 2, r['score']))
