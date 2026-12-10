# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\人员panel.prefab'
docs,g,t,rows,root = A.layout(PREF, 3096, 1204)
def top(r): return 1204 - r[1] - r[3]
def rec(tr, d=0, lim=6):
    r=rows[tr]; print('  '*d + '%-16s x=%.1f top=%.1f %.1fx%.1f' % (r['name'], r['rect'][0], top(r['rect']), r['rect'][2], r['rect'][3]))
    for c in t[tr]['children']:
        if d < lim: rec(c, d+1, lim)
print('---- modules & tab bars')
for tr, r in rows.items():
    if r['name'] in ('井巷List (1)','人员列表','tab条_井巷','tab条_设备','tab条_人员'):
        print('== '+r['name']); rec(tr, 0, 3)
# row templates: children of DeviceList
for tr, r in rows.items():
    if r['name']=='DeviceList':
        for c in t[tr]['children']:
            print('ROW in', r['rect'], ':'); rec(c, 0, 4); break
