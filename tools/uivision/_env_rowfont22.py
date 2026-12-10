# -*- coding: utf-8 -*-
import re, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
go_ids = set()
for row in ['6000000000038302005', '6000000000323839005']:
    for c in t[row]['children']:
        for c2 in t[c]['children']:
            if rows[c2]['name'] == 'Text':
                go_ids.add(t[c2]['go'])
raw = open(PREF, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
n = 0
for i, blk in enumerate(parts):
    if not re.match(r'--- !u!114 &', blk) or 'm_FontSize' not in blk:
        continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
    if not mg or mg.group(1) not in go_ids:
        continue
    nb = re.sub(r'm_FontSize: [0-9.]+', 'm_FontSize: 22', blk)
    nb = re.sub(r'm_FontStyle: -?\d+', 'm_FontStyle: 1', nb)
    if nb != blk:
        parts[i] = nb; n += 1
print('patched', n)
if n:
    open(PREF, 'w', encoding='utf-8', newline='').write(''.join(parts))
