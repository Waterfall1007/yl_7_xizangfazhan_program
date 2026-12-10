# -*- coding: utf-8 -*-
import io, re, os, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
CAN = (3096, 1204)
def dump(pf, roots):
    docs, gos, trs, rows, root = A.layout(pf, *CAN)
    def nm(fid):
        d = trs.get(fid) or {}
        return d.get('name') or (rows.get(fid) or {}).get('name') or '?'
    def kids(fid, depth=0, maxd=1):
        for kid in trs[fid]['children']:
            d = trs[kid]
            print('  ' * (depth + 1) + '%-20s %-32s act=%s spr=%s' % (nm(kid), '(%g,%g,%g,%g)' % tuple(round(v, 1) for v in d['rect']), d.get('act', 1), d.get('sprite')))
            if depth + 1 < maxd: kids(kid, depth + 1, maxd)
    for r in roots:
        print('==', nm(r), 'kids of', r)
        kids(r)
print('----- 视频panel 视频列表')
dump(r'Assets\UIPerfabs\视频panel.prefab', ['1218065273100905579'])
print('----- 环境panel 设备列表')
dump(r'Assets\UIPerfabs\环境panel.prefab', ['4558556250530731692'])
