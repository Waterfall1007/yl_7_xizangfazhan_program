# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
docs, g, t, rows, root = A.layout(r'Assets\UIPerfabs\环境panel.prefab', 3096, 1204)
targets = []
for tr in ['6000000000038302005', '6000000000323839005']:
    for c in t[tr]['children']:
        for c2 in t[c]['children']:
            if rows[c2]['name'] == 'Text':
                targets.append(c2)
print('text transforms:', targets, [(rows[x].get('text'), t[x].get('color')) for x in targets])
