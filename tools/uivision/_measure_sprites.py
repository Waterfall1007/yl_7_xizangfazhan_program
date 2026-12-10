# -*- coding: utf-8 -*-
"""Alpha bounding boxes of the sprites used by the stats module."""
from PIL import Image

FILES = [
    r'Assets\UI\安全集成平台_slices\接入总数.png',
    r'Assets\UI\安全集成平台_slices\摄像头底部光环.png',
    r'Assets\UI\安全集成平台_slices\barHeader.png',
    r'Assets\UI\安全集成平台_slices\视频监控.png',
]
for f in FILES:
    im = Image.open(f).convert('RGBA')
    a = im.getchannel('A')
    bb = a.getbbox()
    print('%-24s size=%s alpha_bbox=%s  w=%d h=%d' % (
        f.split('\\')[-1], im.size, bb, bb[2] - bb[0], bb[3] - bb[1]))
