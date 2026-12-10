# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_rect import layout

docs, gos, trs, rows, root = layout(os.path.join('Assets', 'UIPerfabs', '人员panel.prefab'), 3096, 1204)
print('rows keys sample:', list(rows.items())[:1])
hits = [(fid, r) for fid, r in rows.items() if 'RYItem_row' in str(r.get('name', ''))]
print('generated rows found:', len(hits))
for fid, r in hits[:3]:
    print(' ', fid, r)
print('keys of one row:', list(hits[0][1].keys()) if hits else None)
