# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
docs, g, t, rows, root = A.layout(r'Assets\UIPerfabs\环境panel.prefab', 3096, 1204)
finds = {}
for tr in ['6000000000038302005', '6000000000323839005']:
    for c in t[tr]['children']:
        nm = rows[c]['name']
        if nm in ('ContentPanel',):
            finds.setdefault('cp', []).append(c)
        for c2 in t[c]['children']:
            if rows[c2]['name'] == 'Text':
                finds.setdefault('tx', []).append(c2)
print(finds)
TOOL = r'tools\uivision\apply_rect.py'
def run(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try:
        runpy.run_path(TOOL, run_name='__main__')
    except SystemExit:
        pass
    finally:
        sys.argv = old
PREF = r'Assets\UIPerfabs\环境panel.prefab'
pairs = []
for c in finds['cp']:
    pairs += ['--set', c, '--rect', '44.2,212,382,32']
run([PREF] + pairs)
pairs = []
for c in finds['tx']:
    pairs += ['--set', c, '--rect', '135.2,213,242,30']
run([PREF] + pairs)
