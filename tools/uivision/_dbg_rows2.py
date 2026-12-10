# -*- coding: utf-8 -*-
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_rect import find, layout

P = os.path.join('Assets', 'UIPerfabs', '人员panel.prefab')
docs, gos, trs, rows, root = layout(P, 3096, 1204)
content = find(rows, 'Left/bg/井巷List (2)/DeviceList/Image/ScrollRect/Viewport/Content')[0]
raw = open(P, encoding='utf-8', errors='replace').read()
print('content fid', content, 'in rows:', content in rows)
m = re.search(r'--- !u!224 &' + content + r'\n.*?(?=\n--- !u!)', raw, re.S)
print(m.group(0)[:600] if m else 'DOC NOT FOUND')
print('---- rows with name starting RYItem:')
for fid, r in rows.items():
    if str(r.get('name', '')).startswith('RYItem'):
        print(' ', fid, r['name'], 'parent=', r['parent'])
