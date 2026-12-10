# -*- coding: utf-8 -*-
r"""从 svg_spec 生成的 spec.md（markdown 表格）里挑出大块图形，快速看清版面分区。"""
import io
import re
import sys

P = sys.argv[1] if len(sys.argv) > 1 else r'tools\uivision\out\人员定位.spec.md'
MINA = float(sys.argv[2]) if len(sys.argv) > 2 else 4000

s = io.open(P, encoding='utf-8').read()
rows = []
for l in s.split('\n'):
    if not l.startswith('|'):
        continue
    cells = [c.strip() for c in l.strip().strip('|').split('|')]
    if len(cells) < 6:
        continue
    kind = cells[0]
    if kind not in ('rect', 'path', 'image', 'circle'):
        continue
    try:
        x, y, w, h = [float(cells[i]) for i in range(1, 5)]
    except ValueError:
        continue
    if w * h < MINA:
        continue
    fill = cells[6] if len(cells) > 6 else ''
    rows.append((y, x, kind, w, h, fill))
rows.sort()
for y, x, kind, w, h, fill in rows:
    print('x%7.1f y%7.1f  %-6s %6.1f x %6.1f   %s' % (x, y, kind, w, h, fill[:80]))
print('共 %d 个（面积 >= %d）' % (len(rows), MINA))
