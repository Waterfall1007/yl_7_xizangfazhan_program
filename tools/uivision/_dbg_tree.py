# -*- coding: utf-8 -*-
"""Debug: how deep does the transform tree go, and what do keys/types look like."""
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

docs, gos, trs, rows, root = A.layout(r'Assets\UIPerfabs\人员panel.prefab', 3096, 1204)
k = '3451523995723132793'
print('root children:', trs[k]['children'])
print('any key type:', type(next(iter(trs))), '| rows keys:', type(next(iter(rows))))
w = trs[k]['children'][2]
print('wrapper', w, 'children', trs[w]['children'])
for c in trs[w]['children']:
    print('   child', c, 'in rows?', c in rows, 'name', rows[c]['name'] if c in rows else '-',
          'grandkids', trs[c]['children'][:6])
