# -*- coding: utf-8 -*-
"""1) make the two new logo textures import as Sprites; 2) center the three header titles on their bars."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_hdr_center'
METAS = [r'Assets\UI\安全集成平台_slices\监控设备状态统计 (1).png.meta',
         r'Assets\UI\安全集成平台_slices\监控设备状态统计 (2).png.meta']
META_BACKUP = r'_backups\uivision\meta'

import os
os.makedirs(META_BACKUP, exist_ok=True)

for p in METAS:
    src = io.open(p, encoding='utf-8').read().replace('\r\n', '\n')
    shutil.copy2(p, os.path.join(META_BACKUP, os.path.basename(p)))
    out = src
    for k, old, new in [('enableMipMap', '1', '0'),
                        ('nPOTScale', '1', '0'),
                        ('spriteMode', '0', '1'),
                        ('textureType', '0', '8'),
                        ('alphaIsTransparency', '0', '1')]:
        out, n = re.subn(r'(\n\s*%s: )%s\n' % (k, old), r'\g<1>%s\n' % new, out, count=1)
        assert n == 1, (p, k)
    io.open(p, 'w', encoding='utf-8', newline='\n').write(out)
    print('meta -> sprite:', os.path.basename(p))

TITLES = [1247260491506923985, 1247260492137054211, 3403028504062368698]
txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
heads, ids, bodies = [], [], []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    heads.append(m.group(0))
    ids.append(int(m.group(2)))
    bodies.append(txt[m.end():end])
idx = {i: k for k, i in enumerate(ids)}

shutil.copy2(PREFAB, BACKUP)
for rt in TITLES:
    k = idx[rt]
    bodies[k], n = re.subn(r'y: 171\.5\}', 'y: 165.5}', bodies[k], count=1)
    assert n == 1, rt
    print('title %d y 171.5 -> 165.5' % rt)

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
assert out.startswith('%YAML 1.1')
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('segments', out.count('--- !u!'), 'backup', BACKUP)
