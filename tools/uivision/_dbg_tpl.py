# -*- coding: utf-8 -*-
"""Compare list-template active state with the established convention in 视频panel.prefab."""
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

for prefab in (r'Assets\UIPerfabs\视频panel.prefab', r'Assets\UIPerfabs\人员panel.prefab'):
    docs, gos, trs, rows, root = A.layout(prefab, 3096, 1204)
    print('==', prefab)
    for fid, r in rows.items():
        name = r['name']
        if name.lower().startswith('item') or 'tpl' in name.lower() or 'template' in name.lower():
            act = gos.get(trs[fid]['go'], {}).get('active')
            x, y, w, h = r['rect']
            print('   %-14s act=%-5s rect=(%.0f,%.0f,%.1f,%.1f) kids=%d' % (
                name, act, x, y, w, h, len(r['children'])))
