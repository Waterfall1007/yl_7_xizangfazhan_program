# -*- coding: utf-8 -*-
"""List Text components under given nodes: text, rect(top), fs, colour, active."""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import apply_rect as A  # noqa: E402

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
CANVAS = (3096, 1204)


def main():
    docs, gos, trs, rows, root = A.layout(PREFAB, *CANVAS)
    texts = {}
    for did, (cls, body) in docs.items():
        if cls != '114' or 'm_Text:' not in body:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if not go:
            continue
        val = re.search(r'm_Text: (.*)', body).group(1).strip().strip('"')
        try:
            val = val.encode().decode('unicode_escape')
        except Exception:
            pass
        fs = re.search(r'm_FontSize: ([\d.]+)', body)
        col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+)', body)
        texts[go.group(1)] = (val, fs.group(1) if fs else '?',
                              tuple(round(float(v) * 255) for v in col.groups()) if col else None)
    for spec in sys.argv[1:]:
        hits = A.find(rows, spec)
        if len(hits) != 1:
            print('!! %r %d' % (spec, len(hits)))
            continue
        base = hits[0]
        print('=== %s' % spec)
        stack = [(base, 0)]
        seen = set()
        while stack:
            fid, d = stack.pop()
            if fid in seen:
                continue
            seen.add(fid)
            go = trs[fid]['go']
            act = gos.get(go, {}).get('active')
            if go in texts:
                val, fs, rgb = texts[go]
                x, y, w, h = rows[fid]['rect']
                top = CANVAS[1] - (y + h)
                print('%s%-26s tr=%-20s %7.1f %7.1f %6.1f %5.1f fs=%-3s %s act=%s  %r'
                      % ('  ' * d, rows[fid]['name'][:26], fid, x, top, w, h, fs, rgb, act, val[:40]))
            for c in trs[fid]['children']:
                stack.append((c, d + 1))
    return 0


raise SystemExit(main())
