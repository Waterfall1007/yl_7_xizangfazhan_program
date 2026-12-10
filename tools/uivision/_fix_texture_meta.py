# -*- coding: utf-8 -*-
"""Re-import selected PNGs as Sprites by rewriting their .meta from a known sprite meta."""
import io, re, shutil, os
BASE = r'Assets\UI\安全集成平台_slices\左上列表header-设备列表.png.meta'
TARGETS = [
    r'Assets\UI\安全集成平台_slices\环境监测\井巷工程设备列表.png.meta',
    r'Assets\UI\安全集成平台_slices\环境监测\实时状态统计.png.meta',
    r'Assets\UI\安全集成平台_slices\环境监测\监控设备状态统计.png.meta',
    r'Assets\UI\安全集成平台_slices\监控设备状态统计.png.meta',
]
base = io.open(BASE, encoding='utf-8').read()
assert 'textureType: 8' in base and 'spriteMode: 1' in base, 'base meta is not a sprite'
for p in TARGETS:
    if not os.path.isfile(p):
        print('skip (missing)', p); continue
    cur = io.open(p, encoding='utf-8').read()
    g = re.search(r'^guid: ([0-9a-f]{32})', cur, re.M).group(1)
    shutil.copyfile(p, p + '.bak')
    out = re.sub(r'^guid: [0-9a-f]{32}', 'guid: ' + g, base, count=1, flags=re.M)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(out)
    print('%-90s guid=%s -> sprite' % (p, g))
