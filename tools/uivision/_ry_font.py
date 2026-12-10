# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
for pf in [r'Assets\UIPerfabs\视频panel.prefab', r'Assets\UIPerfabs\环境panel.prefab']:
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    print('====', pf.split(chr(92))[-1])
    for fid in t:
        nm = rows[fid]['name']
        if nm != 'Text':
            continue
        par = rows.get(t[fid]['father'], {}).get('name')
        gp = rows.get(t[t[fid]['father']]['father'], {}).get('name') if t[t[fid]['father']].get('father') else ''
        if gp not in ('RYItem',):
            continue
        print(' Text under %s/%s  fs=%s align=%s color=%s bold=%s txt=%r' % (gp, par, t[fid].get('fontsize'), t[fid].get('align'), t[fid].get('color'), t[fid].get('bold'), (rows[fid].get('text') or '')[:12]))
