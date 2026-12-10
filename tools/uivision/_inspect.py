# -*- coding: utf-8 -*-
"""Dump transform / Image / Text details for one node and its subtree.

Usage: python _inspect.py PREFAB NODE [--depth 3]
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_rect as A  # noqa: E402

CANVAS = (3096, 1204)


def field(body, key):
    m = re.search(r'^  %s: (.*)$' % key, body, re.M)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('node')
    ap.add_argument('--depth', type=int, default=3)
    a = ap.parse_args()

    docs, gos, trs, rows, root = A.layout(a.prefab, *CANVAS)
    hits = A.find(rows, a.node)
    if len(hits) != 1:
        print('!! %r: %d matches' % (a.node, len(hits)))
        return 1
    start = hits[0]
    stack = [(start, 0)]
    while stack:
        tr, depth = stack.pop(0)
        if depth > a.depth:
            continue
        r = rows[tr]
        tbody = docs.get(tr, ('', ''))[1]
        go = trs[tr]['go']
        gbody = docs.get(go, ('', ''))[1]
        print('%s[%s] %-22s rect=(%.1f,top %.1f,%.1f,%.1f) act=%s'
              % ('  ' * depth, tr, r['name'][:22], r['rect'][0],
                 CANVAS[1] - (r['rect'][1] + r['rect'][3]), r['rect'][2], r['rect'][3],
                 field(gbody, 'm_IsActive')))
        for key in ('m_LocalRotation', 'm_LocalScale', 'm_AnchoredPosition',
                    'm_SizeDelta', 'm_AnchorMin', 'm_AnchorMax', 'm_Pivot'):
            v = field(tbody, key)
            if v:
                print('%s    %s: %s' % ('  ' * depth, key, v))
        for did, (cls, body) in docs.items():
            m = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
            if not m or m.group(1) != go:
                continue
            if cls == '114':
                spr = re.search(r'm_Sprite: \{[^}]*\}', body)
                col = re.search(r'm_Color: \{[^}]*\}', body)
                rc = re.search(r'm_RaycastTarget: (\d)', body)
                print('%s    Image sprite=%s raycast=%s colour=%s'
                      % ('  ' * depth, spr.group(0) if spr else '-', rc.group(1) if rc else '?',
                         col.group(0) if col else '-'))
            elif cls == 've.Text' or 'm_Text' in body:
                txt = field(body, 'm_Text') or ''
                fs = field(body, 'm_FontSize')
                col = re.search(r'm_Color: \{[^}]*\}', body)
                al = field(body, 'm_Alignment')
                print('%s    Text fs=%s align=%s colour=%s text=%r'
                      % ('  ' * depth, fs, al, col.group(0) if col else '-', txt[:40]))
        for child in trs[tr].get('children', []):
            stack.append((child, depth + 1))
    return 0


raise SystemExit(main())
