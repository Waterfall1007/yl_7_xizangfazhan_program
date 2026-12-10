# -*- coding: utf-8 -*-
"""环境panel: keep the module's own tab bar active so it shows when the module shows."""
import io, re, shutil, os

P = os.path.join('Assets', 'UIPerfabs', '环境panel.prefab')
shutil.copy2(P, os.path.join('_backups', 'uivision', '环境panel.prefab.before_tabbar3'))
raw = io.open(P, encoding='utf-8', errors='replace').read()
orig = raw

TARGETS = {
    '6744969455031905794': ('tab条_设备', '1'),   # bar inside 设备列表 module -> follow the module
}

for gid, (label, val) in TARGETS.items():
    pat = re.compile(r'(--- !u!1 &' + gid + r'\n(?:.*?\n)*?  m_IsActive: )(\d)')
    m = pat.search(raw)
    if not m:
        print('!! not found', label, gid)
        continue
    print('%-16s m_IsActive %s -> %s' % (label, m.group(2), val))
    raw = raw[:m.start()] + m.group(1) + val + raw[m.end():]

if raw != orig:
    io.open(P, 'w', encoding='utf-8', newline='').write(raw)
    print('written', len(raw))
else:
    print('no change')
