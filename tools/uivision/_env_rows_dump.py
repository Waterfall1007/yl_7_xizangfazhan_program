# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
docs, g, t, rows, root = A.layout(r'Assets\UIPerfabs\环境panel.prefab', 3096, 1204)
print('root children:', [rows[c]['name'] for c in t[root]['children']])
for tr in ['6000000000038302005', '6000000000323839005']:
    print('==== RYItem', tr)
    def walk(fid, d=0):
        r = rows[fid]['rect']
        print('  ' * d + '%-14s (%g,%g) %gx%g spr=%s fs=%s txt=%r' % (rows[fid]['name'], round(r[0],1), round(r[1],1), round(r[2],1), round(r[3],1), (t[fid].get('sprite') or '-')[:8], t[fid].get('fontsize'), (rows[fid].get('text') or '')[:10]))
        for c in t[fid]['children']:
            walk(c, d+1)
    walk(tr)
