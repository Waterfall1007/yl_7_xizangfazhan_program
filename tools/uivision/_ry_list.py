# -*- coding: utf-8 -*-
import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
from PIL import Image
root = r"Assets\UI\安全集成平台_slices"
for f in sorted(os.listdir(root)):
    if not f.endswith('.png'):
        continue
    p = os.path.join(root, f)
    print("%-26s %s" % (f, Image.open(p).size))
