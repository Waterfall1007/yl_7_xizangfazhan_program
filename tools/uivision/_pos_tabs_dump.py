# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
for pref in [r'Assets\UIPerfabs\人员panel.prefab']:
    docs,g,t,rows,root = A.layout(pref, 3096, 1204)
    def top(r): return 1204 - r[1] - r[3]
    def rec(tr, d=0):
        r=rows[tr]; print('  '*d + '%-14s x=%.1f top=%.1f %.1fx%.1f act=%d' % (r['name'], r['rect'][0], top(r['rect']), r['rect'][2], r['rect'][3], r.get('act',1)))
        for c in t[tr]['children']: rec(c, d+1)
    print('#### '+pref)
    for nm in ['设备列表','井巷List (1)','Changebuttons (1)']:
        for tr, r in rows.items():
            if r['name']==nm:
                print('== '+nm); rec(tr); break

