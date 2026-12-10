# -*- coding: utf-8 -*-
"""Locate nodes that use given sprite guids, printing their path/rect/raycast/active.

Usage: python _find_sprite.py PREFAB GUID [GUID...]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_rect as A  # noqa: E402

CANVAS = (3096, 1204)


def main():
    prefab = sys.argv[1]
    guids = [g.lower() for g in sys.argv[2:]]
    docs, gos, trs, rows, root = A.layout(prefab, *CANVAS)
    owners = {}
    for did, (cls, body) in docs.items():
        if cls != '114' or 'm_Sprite:' not in body:
            continue
        m = re.search(r'm_Sprite: \{fileID: \d+(?:, guid: (\w+))?', body)
        if not m or not m.group(1) or m.group(1).lower() not in guids:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if not go:
            continue
        rc = re.search(r'm_RaycastTarget: (\d)', body)
        en = re.search(r'm_Enabled: (\d)', body)
        col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+), a: ([-\d.e]+)', body)
        owners.setdefault(go.group(1), []).append((m.group(1), rc.group(1) if rc else '?',
                                                   en.group(1) if en else '?',
                                                   col.groups() if col else None))
    for go, infos in owners.items():
        ns = [t for t in trs if trs[t]['go'] == go]
        if not ns:
            print('!! go %s has no transform' % go)
            continue
        tr = ns[0]
        x, y, w, h = rows[tr]['rect']
        path = A.node_path(trs, rows, tr) if hasattr(A, 'node_path') else rows[tr]['name']
        print('%-26s tr=%-20s %7.1f %7.1f %6.1f %5.1f act=%s  %s'
              % (rows[tr]['name'][:26], tr, x, CANVAS[1] - (y + h), w, h,
                 gos.get(go, {}).get('active'), path))
        for g, rc, en, col in infos:
            print('      sprite=%s raycast=%s enabled=%s rgba=%s' % (g[:8], rc, en, col))
    return 0


raise SystemExit(main())
