# -*- coding: utf-8 -*-
"""Inspect sibling order (z) under the two modules + item, and row-template geometry."""
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

path = r'Assets\UIPerfabs\人员panel.prefab'
docs, gos, trs, rows, root = A.layout(path, 3096, 1204)


def show(tid, label, depth=0):
    r = rows.get(tid)
    if not r:
        print('  ' * depth + 'MISSING %s' % tid)
        return
    x, y, w, h = r['rect']
    top = 1204 - (y + h)
    print('%s[%s] %s  rect=(%.1f,top %.1f,%.1f,%.1f)' % (
        '  ' * depth, tid, r['name'], x, top, w, h))
    for i, c in enumerate(r['children']):
        show(c, label, depth + 1)


for tid, label in (('3451523995723132793', 'mod1'), ('3428605403639540078', 'mod2')):
    print('==== %s' % label)
    show(tid, label)
print('==== item under mod2')
show('1505288652825245998', 'item', 1)
print('==== row template')
show('4136549044977737496', 'rowtpl', 1)
