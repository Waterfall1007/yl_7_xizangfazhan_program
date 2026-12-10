# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def dump(pf, tr):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    def walk(fid, depth=0):
        d = t[fid]
        r = rows[fid]['rect']
        top = 1204 - (r[1] + r[3])
        print('  ' * depth + '%-16s (%g,%g) %gx%g spr=%-9s txt=%r' % (rows[fid]['name'], round(r[0], 1), round(top, 1), round(r[2], 1), round(r[3], 1), (d.get('sprite') or '-'), rows[fid].get('text') or ''))
        for c in d['children']:
            walk(c, depth + 1)
    walk(tr)
print('=== 视频panel RYItem')
dump(r'Assets\UIPerfabs\视频panel.prefab', '1218065274328697851')
print('=== 环境panel RYItem (导入后)')
dump(r'Assets\UIPerfabs\环境panel.prefab', '6000000000158589005')
