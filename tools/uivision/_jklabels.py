# -*- coding: utf-8 -*-
"""Dump the label/value columns of 检卡实时监测 in VLayout order.

Prints, for the two stacked holders under the module data block: child index,
transform fileID, GameObject fileID, active flag, text, font size, colour and the
authored rect, so each label can be positioned individually.

Usage: python _jklabels.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apply_rect as A  # noqa: E402

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
CANVAS = (3096, 1204)
HOLDERS = ['3325978107235899537', '5523128787025291125']


def main() -> int:
    docs, gos, trs, rows, root = A.layout(PREFAB, *CANVAS)
    for h in HOLDERS:
        r = rows[h]
        print('holder %s  %-10s rect %s' % (h, r['name'], tuple(round(v, 1) for v in r['rect'])))
        for i, c in enumerate(r['children']):
            cr = rows.get(c)
            if cr is None:
                continue
            go = trs[c]['go']
            act = gos.get(go, {}).get('active', '?')
            fs = col = ''
            for fid, (cls, body) in docs.items():
                if cls == 'MonoBehaviour' and ('m_GameObject: {fileID: %s}' % go) in body:
                    m = re.search(r'm_FontSize:\s*(\d+)', body)
                    fs = m.group(1) if m else ''
                    m = re.search(r'm_Color:\s*\{([^}]*)\}', body)
                    col = m.group(1).strip() if m else ''
                    break
            print('  [%d] tr=%s go=%s act=%s %-14s fs=%s %r  rect %s' % (
                i, c, go, act, cr['name'], fs, cr['text'],
                tuple(round(v, 1) for v in cr['rect'])))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
