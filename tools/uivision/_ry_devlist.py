# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def dump(pf, name, depth=3):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    cands = [f for f in t if rows.get(f, {}).get('name') == name]
    print('====', pf.split(chr(92))[-1], name, 'transforms:', cands)
    for tr in cands:
        par = rows.get(t[tr]['father'], {}).get('name')
        print('  (parent %s)' % par)
        def walk(fid, d=0):
            if d > depth: return
            r = rows[fid]['rect']; top = 1204 - (r[1] + r[3])
            print('  ' + '  ' * d + '%-14s (%g,%g) %gx%g act=%s' % (rows[fid]['name'], round(r[0],1), round(top,1), round(r[2],1), round(r[3],1), rows[fid].get('anim', '')))
            for c in t[fid]['children']:
                walk(c, d + 1)
        walk(tr)
dump(r'Assets\UIPerfabs\视频panel.prefab', 'DeviceList', 2)
dump(r'Assets\UIPerfabs\环境panel.prefab', 'DeviceList', 2)
