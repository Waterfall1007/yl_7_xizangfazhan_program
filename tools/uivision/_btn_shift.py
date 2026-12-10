# -*- coding: utf-8 -*-
"""Shift the top-bar / bottom-bar controls left so they clear the right module column (x >= 1057)."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_btn_shift'

# rt id -> (old x, new x, note)
MOVES = {
    2464968579489614059: (1044.0, 990.0, '看板'),
    1247260493468588307: (1093.0, 1029.0, '收起'),
    398755465857724095: (760.0, 745.0, '消警btn'),
    6042485557339503102: (880.0, 860.0, '复位btn'),
    2955025413941552398: (1000.0, 975.0, '指南针 (1)'),
}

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
for rt, (ox, nx, note) in MOVES.items():
    k = idx[rt]
    bodies[k], n = re.subn(r'(m_AnchoredPosition: \{x: )[-\d.]+(, y: )',
                           r'\g<1>%s\g<2>' % ('%g' % nx), bodies[k], count=1)
    assert n == 1, (note, rt)
    print('%-10s x %g -> %g' % (note, ox, nx))

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
assert out.startswith('%YAML 1.1')
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('segments', out.count('--- !u!'), 'backup', BACKUP)

