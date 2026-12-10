# -*- coding: utf-8 -*-
"""Point the module 2 / module 3 logos at their own sprites."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_logo'
OLD = '{fileID: 21300000, guid: e07fb9fb4bb814841988125e36b2195b, type: 3}'
NEW = {
    1677808634429094784: '{fileID: 21300000, guid: fadde4d742603654b8ab25b055da38b1, type: 3}',  # 井下环境报警监测
    3735847155064101462: '{fileID: 21300000, guid: 3eab0e26e8f33a84c94ccaa8841894ac, type: 3}',  # 历史报警次数统计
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
for cid, new in NEW.items():
    k = idx[cid]
    assert 'm_Sprite:' in bodies[k], cid
    bodies[k], n = re.subn(re.escape(OLD), new, bodies[k], count=1)
    assert n == 1, (cid, n)
    print('logo %d -> %s' % (cid, new))

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
assert out.startswith('%YAML 1.1'), out[:20]
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('segments', out.count('--- !u!'), 'backup', BACKUP)
