# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def find_go(pf, goname):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    for go, d in g.items():
        if isinstance(d, dict) and d.get('name') == goname:
            tr = d.get('transform') or d.get('tr')
            return go, tr, t, rows
    return None, None, t, rows
for pf in [r'Assets\UIPerfabs\环境panel.prefab', r'Assets\UIPerfabs\视频panel.prefab']:
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    print('=====', pf.split(chr(92))[-1])
    for go, d in g.items():
        if isinstance(d, dict) and d.get('name') in ('item', 'RYItem'):
            tr = d.get('transform') or d.get('tr') or d.get('tr_id')
            print(' GO %s name=%s transform=%s' % (go, d.get('name'), tr))
            if tr and tr in t:
                par = t[tr]['father']
                print('   parent:', par, rows.get(par, {}).get('name'))
                def walk(fid, dep=0):
                    r = rows[fid]['rect']; top = 1204 - (r[1] + r[3])
                    print('   ' + '  ' * dep + '%-14s (%g,%g) %gx%g spr=%s txt=%r' % (rows[fid]['name'], round(r[0],1), round(top,1), round(r[2],1), round(r[3],1), (t[fid].get('sprite') or '-')[:10], rows[fid].get('text') or ''))
                    for c in t[fid]['children']:
                        walk(c, dep + 1)
                walk(tr)
