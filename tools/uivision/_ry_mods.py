# -*- coding: utf-8 -*-
"""Dump module subtrees (rect / active / sprite / text) for planning frame restyle.

Usage: python _ry_mods.py PREFAB NAME [NAME...]
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_rect import layout, find  # noqa: E402

IDX = os.path.join(HERE, 'out', 'guid_index.json')
INV = json.load(io.open(IDX, encoding='utf-8-sig')) if os.path.isfile(IDX) else {}


def main():
    prefab = sys.argv[1]
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    for spec in sys.argv[2:]:
        hits = find(rows, spec)
        if len(hits) != 1:
            print('!! %r: %d matches' % (spec, len(hits)))
            continue
        start = hits[0]
        print('=== %s  tr=%s' % (spec, start))
        stack = [(start, 0)]
        while stack:
            fid, d = stack.pop()
            info = trs[fid]
            go = info['go']
            g = gos.get(go, {})
            rx, ry, rw, rh = rows[fid]['rect']
            top = 1204.0 - (ry + rh)
            r = {'x': rx, 'y': top, 'w': rw, 'h': rh}
            pad = '  ' * d
            label = g.get('name', '?')
            extra = []
            # components
            for did, (cls, body) in docs.items():
                if not re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
                    continue
                if cls == '114':
                    sp = re.search(r'm_Sprite: \{fileID: (\d+)(?:, guid: (\w+))?', body)
                    gd = sp.group(2) if sp and sp.group(2) else None
                    nm = INV.get(gd, '') if gd else ''
                    nm = os.path.basename(nm) if nm else ('-' if gd is None else gd[:8])
                    col = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', body)
                    extra.append('IMG[%s] rgba=%s' % (nm, ','.join('%.2f' % float(v) for v in col.groups()) if col else '-'))
                elif cls == '222':
                    txt = re.search(r'm_Text: (.*)', body)
                    fs = re.search(r'm_FontSize: ([\d.]+)', body)
                    extra.append('TXT[%s] fs=%s' % (txt.group(1)[:24] if txt else '', fs.group(1) if fs else '?'))
            print('%s%-28s %7.1f %7.1f %7.1f %7.1f act=%s %s' % (
                pad, label[:28], r['x'], r['y'], r['w'], r['h'], g.get('active', '?'), ' '.join(extra)))
            kids = [c for c in rows if trs[c].get('father') == fid]
            for c in reversed(kids):
                stack.append((c, d + 1))
    return 0


sys.exit(main())
