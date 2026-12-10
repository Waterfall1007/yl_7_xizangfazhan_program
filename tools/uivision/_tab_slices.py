# -*- coding: utf-8 -*-
"""比较两张 tab 条切片左右半区的亮度，判断高亮在哪一侧；并打印 guid。"""
import json
import os
import sys

import numpy as np
from PIL import Image

root = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
slices = os.path.join(root, r"Assets\UI\安全集成平台_slices")
idx = json.load(open(os.path.join(root, r"tools\uivision\out\guid_index.json"),
                     encoding="utf-8-sig"))
rev = {}
for g, p in idx.items():
    rev[os.path.normcase(p)] = g

names = [
    "左上列表header-井巷工程.png",
    "左上列表header-设备列表.png",
    "视频监控-井巷工程.png",
    "视频监控-设备列表.png",
]
for n in names:
    p = os.path.join(slices, n)
    if not os.path.exists(p):
        print("!! missing", n)
        continue
    im = Image.open(p).convert("RGB")
    a = np.array(im).astype(float)
    w = im.size[0]
    left = a[:, :w // 2].mean()
    right = a[:, w // 2:].mean()
    g = rev.get(os.path.normcase(os.path.relpath(p, root)))
    print("%-28s %s guid=%s  left=%.1f right=%.1f  -> %s"
          % (n, im.size, g, left, right,
             "LEFT亮" if left > right + 3 else ("RIGHT亮" if right > left + 3 else "两侧相近")))
