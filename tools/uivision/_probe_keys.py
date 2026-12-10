# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
docs, gos, trs, rows, root = A.layout(r'Assets\UIPerfabs\环境panel.prefab', 3096, 1204)
k = '4558556250530731692'
print('rows keys', sorted(rows[k].keys()))
print('trs keys', sorted((trs.get(k) or {}).keys()))
print('rows sample', {x: (rows[k][x] if not isinstance(rows[k][x], bool) else rows[k][x]) for x in list(rows[k])[:6]})
print('trs kids', (trs.get(k) or {}).get('children')[:3])
