# -*- coding: utf-8 -*-
"""在 mod2_mock.png 的三联图里分别量「环形」和「六边形」的包围盒，判断尺寸差异。

用法: _cmp_mod2.py [mock.png]
"""
import os
import sys

import numpy as np
from PIL import Image

root = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root, r"tools\uivision\out\mod2_mock.png")
im = Image.open(p).convert("RGB")
a = np.array(im).astype(int)
H, W, _ = a.shape
pw = W // 3
print("mock", im.size, "panel width", pw)

for i, label in enumerate(["设计稿", "prefab合成", "差异"]):
    sub = a[:, i * pw:(i + 1) * pw]
    # 亮蓝色（环形）：B 高、R 低、G 中高
    blue = (sub[..., 2] > 180) & (sub[..., 0] < 120) & (sub[..., 1] > 100) & (sub[..., 1] < 200)
    ys, xs = np.where(blue)
    if len(xs):
        print("%s 亮蓝(环/描边) bbox x %d..%d y %d..%d  w=%d h=%d"
              % (label, xs.min(), xs.max(), ys.min(), ys.max(),
                 xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    # 只取右侧 1/2 区域再量一次，隔离环形
    half = sub[:, pw // 2:]
    blue2 = (half[..., 2] > 180) & (half[..., 0] < 120) & (half[..., 1] > 100) & (half[..., 1] < 200)
    ys, xs = np.where(blue2)
    if len(xs):
        print("   右半区 环 bbox x %d..%d y %d..%d  w=%d h=%d"
              % (xs.min(), xs.max(), ys.min(), ys.max(),
                 xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
