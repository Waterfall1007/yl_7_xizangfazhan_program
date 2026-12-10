# -*- coding: utf-8 -*-
import sys, runpy, re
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

# 1) 列表上移、行高 30
pairs = []
for dl in ['1781322279334312131', '7891718448008471108']:
    pairs += ['--set', dl, '--rect', '44.2,200,382,412']
ar([PREF] + pairs)
pairs = []
for row in ['6000000000038302005', '6000000000323839005']:
    pairs += ['--set', row, '--rect', '44.2,200,382,30']
    for c in A.layout(PREF, 3096, 1204)[2][row]['children']:
        pairs += ['--set', c, '--rect', '44.2,200,382,30']
ar([PREF] + pairs)
# 2) tab 按钮切半
ar([PREF, '--set', '5847482094272204642', '--rect', '30.2,123.3,204,47',
        '--set', '5094567074237745639', '--rect', '234.2,123.3,204,47'])
# 3) tab 文字居中到各自半区
ar([PREF, '--set', '1257031062135985645', '--rect', '72.2,133.8,120,26',
        '--set', '6630034513373001681', '--rect', '276.2,133.8,120,26'])
