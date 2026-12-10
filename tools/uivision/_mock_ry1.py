# -*- coding: utf-8 -*-
"""人员定位 模块① 合成校验：把切图按 prefab 矩形画到黑底，与设计稿裁切并排 + 差异热力图。"""
import os

from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SL = os.path.join(ROOT, 'Assets', 'UI', '安全集成平台_slices')
DESIGN = os.path.join(ROOT, 'tools', 'uivision', 'out', '安全集成平台-人员定位@2x.png')
OUT = os.path.join(ROOT, 'tools', 'uivision', 'out')

CW, CH = 3096, 1204
# (path, x, y, w, h) —— 与 prefab 矩形一致（设计坐标）
ITEMS = [
    (os.path.join(SL, '人员定位', '列表.png'), 30.2, 165, 410.3, 738.3),
    (os.path.join(SL, '视频监控-设备列表.png'), 32.5, 118, 408, 47),
]


def main():
    canvas = Image.new('RGB', (CW, CH), (0, 6, 24))
    for path, x, y, w, h in ITEMS:
        im = Image.open(path).convert('RGBA')
        im = im.resize((int(round(w)), int(round(h))), Image.LANCZOS)
        canvas.paste(im, (int(round(x)), int(round(y))), im)

    box = (0, 100, 470, 960)          # 设计坐标裁切范围
    d = Image.open(DESIGN).convert('RGB').crop([v * 2 for v in box]).resize(
        (box[2] - box[0], box[3] - box[1]), Image.LANCZOS)
    m = canvas.crop(box)
    diff = ImageChops.difference(d, m).convert('L').point(lambda v: min(255, v * 3)).convert('RGB')

    W, H = d.size
    sheet = Image.new('RGB', (W * 3 + 20, H), (0, 0, 0))
    sheet.paste(d, (0, 0))
    sheet.paste(m, (W + 10, 0))
    sheet.paste(diff, (W * 2 + 20, 0))
    p = os.path.join(OUT, 'ry1_mock.png')
    sheet.save(p)
    print('saved', p, sheet.size)

    import numpy as np
    a = np.asarray(d, dtype=np.int16)
    b = np.asarray(m, dtype=np.int16)
    dd = np.abs(a - b).mean()
    print('mean|diff| = %.2f   >32 像素占比 %.2f%%'
          % (dd, (np.abs(a - b).max(axis=2) > 32).mean() * 100))


if __name__ == '__main__':
    main()
