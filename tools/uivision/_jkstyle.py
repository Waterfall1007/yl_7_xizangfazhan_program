# -*- coding: utf-8 -*-
"""Print the UI Text style block (font data) for the given transforms.

Usage: python _jkstyle.py TR [TR ...]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apply_rect as A  # noqa: E402

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
CANVAS = (3096, 1204)


def main() -> int:
    docs, gos, trs, rows, root = A.layout(PREFAB, *CANVAS)
    for spec in sys.argv[1:]:
        tr = trs.get(spec)
        if tr is None:
            print(spec, 'not a transform')
            continue
        go = tr['go']
        for fid, (cls, body) in docs.items():
            if 'm_GameObject: {fileID: %s}' % go in body and 'm_FontData' in body:
                m = re.search(r'm_FontData:\n((?:    .*\n)+)', body)
                align = re.search(r'm_Alignment:\s*(\d+)', body)
                overflow = re.search(r'm_HorizontalOverflow:\s*(\d+)', body)
                print('%-22s %-12s align=%s overflow=%s lineSpacing=%s' % (
                    spec, rows[spec]['name'],
                    align.group(1) if align else '?',
                    overflow.group(1) if overflow else '?',
                    re.search(r'm_LineSpacing:\s*([\d.]+)', body).group(1)
                    if re.search(r'm_LineSpacing:\s*([\d.]+)', body) else '?'))
                if m:
                    print(m.group(1))
                break
        else:
            print(spec, 'no text component')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
