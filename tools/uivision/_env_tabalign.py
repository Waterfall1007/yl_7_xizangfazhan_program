# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOL = r'tools\uivision\apply_rect.py'
def ar(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try: runpy.run_path(TOOL, run_name='__main__')
    except SystemExit: pass
    finally: sys.argv = old
pairs = []
for btn, lbl in [('8474127706690539981','8974993117868640822'), ('7988863169169937682','1712089996026164558')]:
    pass
pairs += ['--set','8474127706690539981','--rect','32.5,118,216.7,47']
pairs += ['--set','8974993117868640822','--rect','97.5,128.5,120,30']
pairs += ['--set','7988863169169937682','--rect','235.8,118,217,47']
pairs += ['--set','1712089996026164558','--rect','300,128.5,120,30']
pairs += ['--set','5847482094272204642','--rect','32.5,118,216.7,47']
pairs += ['--set','1257031062135985645','--rect','97.5,128.5,120,30']
pairs += ['--set','5094567074237745639','--rect','235.8,118,217,47']
pairs += ['--set','6630034513373001681','--rect','300,128.5,120,30']
ar([PREF] + pairs)
print('tab geometry aligned')
