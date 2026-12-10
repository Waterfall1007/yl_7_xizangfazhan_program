# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOL = r'tools\uivision\apply_rect.py'
def ar(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try: runpy.run_path(TOOL, run_name='__main__')
    except SystemExit: pass
    finally: sys.argv = old

docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
pairs = []
for row in ['6000000000038302005', '6000000000323839005']:
    pairs += ['--set', row, '--rect', '44.2,200,382,32']
    for c in t[row]['children']:
        nm = rows[c]['name']
        if nm == 'ContentPanel':
            pairs += ['--set', c, '--rect', '44.2,200,382,32']
        for c2 in t[c]['children']:
            n2 = rows[c2]['name']
            if n2 == 'ArrowButton':
                pairs += ['--set', c2, '--rect', '78.8,199,55.3,32']
            elif n2 == 'chevron':
                pairs += ['--set', c2, '--rect', '96.5,210.7,20,10']
            elif n2 == 'Toggle':
                pairs += ['--set', c2, '--rect', '65.9,205.4,19.1,19.1']
                for c3 in t[c2]['children']:
                    pairs += ['--set', c3, '--rect', '65.9,205.4,19.1,19.1']
            elif n2 == 'Text':
                pairs += ['--set', c2, '--rect', '135.2,200,242,30']
ar([PREF] + pairs)
print('rows fixed')
