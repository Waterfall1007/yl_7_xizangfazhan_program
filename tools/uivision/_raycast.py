# -*- coding: utf-8 -*-
"""List Images that can swallow clicks: raycast=1, printing alpha, size, active, path.

Usage: python _raycast.py PREFAB [--min-area 0]
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_rect as A  # noqa: E402

CANVAS = (3096, 1204)


def path_of(trs, rows, tr, root):
    parts = []
    cur = tr
    seen = set()
    while cur and cur not in seen and cur != root:
        seen.add(cur)
        parts.append(rows[cur]['name'])
        cur = trs.get(cur, {}).get('parent')
    return '/'.join(reversed(parts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('--min-area', type=float, default=0)
    ap.add_argument('--alpha-max', type=float, default=1.01)
    a = ap.parse_args()

    docs, gos, trs, rows, root = A.layout(a.prefab, *CANVAS)
    out = []
    for did, (cls, body) in docs.items():
        if cls != '114' or 'm_RaycastTarget: 0' in body:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if not go:
            continue
        en = re.search(r'm_Enabled: (\d)', body)
        col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+), a: ([-\d.e]+)', body)
        alpha = float(col.group(4)) if col else 1.0
        spr = re.search(r'm_Sprite: \{fileID: (\d+)', body)
        trs_of_go = [t for t in trs if trs[t]['go'] == go.group(1)]
        if not trs_of_go:
            continue
        tr = trs_of_go[0]
        x, y, w, h = rows[tr]['rect']
        area = w * h
        if area < a.min_area or alpha > a.alpha_max:
            continue
        out.append((area, rows[tr]['name'], tr, x, CANVAS[1] - (y + h), w, h, alpha,
                    en.group(1) if en else '?', spr.group(1) if spr else '0',
                    gos.get(go.group(1), {}).get('active'), path_of(trs, rows, tr, root)))
    out.sort(reverse=True)
    for area, name, tr, x, top, w, h, alpha, en, spr, act, path in out:
        print('%9.0f  %-24s %7.1f %7.1f %7.1f %6.1f a=%.2f en=%s spr=%s act=%s  %s'
              % (area, name[:24], x, top, w, h, alpha, en, spr, act, path))
    print('%d image(s)' % len(out))
    return 0


raise SystemExit(main())
