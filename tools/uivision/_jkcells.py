# -*- coding: utf-8 -*-
"""Print header/row cell texts, active flags, and current rects so columns can be mapped."""
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

path = r'Assets\UIPerfabs\人员panel.prefab'
docs, gos, trs, rows, root = A.layout(path, 3096, 1204)

for holder, label in (('2853774792672486041', 'HEADER'), ('2253313222299314285', 'ROW')):
    print('==', label)
    r = rows[holder]
    for i, c in enumerate(r['children']):
        row = rows.get(c)
        if not row:
            continue
        go = trs[c]['go']
        g = gos.get(go, {})
        x, y, w, h = row['rect']
        print('  [%d] tr=%s act=%s size=%.1fx%.1f top=%.1f x=%.1f text=%r' % (
            i, c, g.get('active'), w, h, 1204 - (y + h), x, row['text']))
