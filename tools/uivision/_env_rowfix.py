# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
TOOL = r'tools\uivision\apply_rect.py'
def run(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try:
        runpy.run_path(TOOL, run_name='__main__')
    except SystemExit as e:
        pass
    finally:
        sys.argv = old
PREF = r'Assets\UIPerfabs\环境panel.prefab'
pairs = []
for tr in ['6000000000038302005', '6000000000323839005']:
    # 行模板宽 382（跟 DeviceList 同宽），高度 32
    pairs += ['--set', tr, '--rect', '44.2,212,382,32']
    pass
run([PREF] + pairs)
TOOL2 = r'tools\uivision\set_text.py'
def run2(args):
    old = sys.argv[:]
    sys.argv = [TOOL2] + args
    try:
        runpy.run_path(TOOL2, run_name='__main__')
    except SystemExit as e:
        print('exit:', e)
    finally:
        sys.argv = old
for tr in ['6000000000038302034', '6000000000323839034']:
    run2([PREF, '--node', tr, '--text', ''])
print('done')
