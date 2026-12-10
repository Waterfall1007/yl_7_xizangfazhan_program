# -*- coding: utf-8 -*-
"""List raycast-on UI images whose rect intersects a given design-space window."""
import os, sys, re, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_rect as A

ap = argparse.ArgumentParser()
ap.add_argument('prefab')
ap.add_argument('window', help='x0,y0,x1,y1 (design top-left space)')
ap.add_argument('--only-no-sprite', action='store_true', help='only nodes without a sprite')
a = ap.parse_args()
x0, y0, x1, y1 = [float(v) for v in a.window.split(',')]

docs, gos, trs, rows, root = A.layout(a.prefab, 3096, 1204)
out = []
for tr, info in rows.items():
    go = trs[tr]['go']
    body = docs.get(go, ('', ''))[1]
    if not body:
        continue
    for did, (cls, cbody) in docs.items():
        m = re.search(r'm_GameObject: \{fileID: (\d+)\}', cbody)
        if not m or m.group(1) != go or cls != '114':
            continue
        rc = re.search(r'm_RaycastTarget: (\d)', cbody)
        if not rc or rc.group(1) != '1':
            continue
        spr = re.search(r'm_Sprite: \{fileID: (\d+)(, guid: (\w+))?', cbody)
        has_sprite = bool(spr and spr.group(1) != '0' and spr.group(3))
        if a.only_no_sprite and has_sprite:
            continue
        col = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', cbody)
        alpha = float(col.group(4)) if col else 1.0
        rx, ry, rw, rh = info['rect']
        top = 1204 - (ry + rh)
        if rx + rw <= x0 or rx >= x1 or top + rh <= y0 or top >= y1:
            continue
        out.append((rw*rh, rx, top, rw, rh, alpha, has_sprite, spr.group(3) if has_sprite else '',
                    info['name'], tr))
out.sort(reverse=True)
for area, rx, tp, rw, rh, alpha, hs, guid, name, tr in out:
    print('%7.0f a=%.2f spr=%-5s %-18s (%.1f,%.1f,%.1f,%.1f) tr=%s'
          % (area, alpha, 'yes' if hs else 'no', name[:18], rx, tp, rw, rh, tr))
print('total', len(out))
