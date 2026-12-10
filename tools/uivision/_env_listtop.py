# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
pairs = []
for dl in ['1781322279334312131', '7891718448008471108']:
    pairs += ['--set', dl, '--rect', '44.2,246,382,374']
for row in ['6000000000038302005', '6000000000323839005']:
    pairs += ['--set', row, '--rect', '44.2,246,382,32']
    for c in t[row]['children']:
        pairs += ['--set', c, '--rect', '44.2,246,382,32']
TOOL = r'tools\uivision\apply_rect.py'
old = sys.argv[:]
sys.argv = [TOOL, PREF] + pairs
try:
    runpy.run_path(TOOL, run_name='__main__')
except SystemExit:
    pass
finally:
    sys.argv = old
