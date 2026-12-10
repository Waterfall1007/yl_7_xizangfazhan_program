# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def rows_of(pf, root_hint):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    # find RYItem under given parent name
    for f in t:
        if rows.get(f, {}).get('name') == 'RYItem':
            par = rows.get(t[f]['father'], {}).get('name')
            if par == root_hint:
                out = []
                def walk(fid, d=0):
                    out.append(('  ' * d) + '%s|spr=%s|txt=%r' % (rows[fid]['name'], (t[fid].get('sprite') or '-')[:8], rows[fid].get('text') or ''))
                    for c in t[fid]['children']: walk(c, d + 1)
                walk(f)
                return out
    return []
old = rows_of(r'_backups\uivision\环境panel.prefab.importRYItem.095358', 'DeviceList')
new = rows_of(r'Assets\UIPerfabs\环境panel.prefab', 'DeviceList')
print('--- 环境 原行模板 (%d 行)' % len(old))
print('\n'.join(old))
print('--- 环境 现在的行模板 (%d 行)' % len(new))
print('\n'.join(new))
