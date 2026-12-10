# -*- coding: utf-8 -*-
"""Give the table header row a real sprite so its background actually renders."""
import io
import os
import re
import shutil

P = r'Assets\UIPerfabs\环境panel.prefab'
IMG = 8600000000000000002
GUID = 'd6f12863a132c9db6cff50dc350a932d'   # Assets\UI\首页_slices\地点行底_白.png

raw = io.open(P, encoding='utf-8', newline='').read()
assert '--- !u!114 &%d\n' % IMG in raw, 'header image component missing'
old = '  m_Sprite: {fileID: 0}\n  m_Type: 0\n'
new = '  m_Sprite: {fileID: 21300000, guid: %s, type: 3}\n  m_Type: 0\n' % GUID
assert raw.count(old) >= 1
i = raw.index('--- !u!114 &%d\n' % IMG)
j = raw.index('  m_Sprite: {fileID: 0}\n  m_Type: 0\n', i)
assert j - i < 2000, 'sprite field not inside header image'
raw = raw[:j] + new + raw[j + len(old):]

bak = r'_backups\uivision\环境panel.prefab.before_hdr_sprite'
if not os.path.exists(bak):
    shutil.copy2(P, bak)
io.open(P, 'w', encoding='utf-8', newline='').write(raw)
print('patched header sprite ->', GUID)
