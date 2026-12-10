# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
TOOL = r'tools\uivision\_import_sub.py'
def run(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try:
        runpy.run_path(TOOL, run_name='__main__')
    except SystemExit as e:
        print('exit:', e)
    finally:
        sys.argv = old
SRC = r'Assets\UIPerfabs\视频panel.prefab'
DST = r'Assets\UIPerfabs\环境panel.prefab'
for parent in ['1781322279334312131', '7891718448008471108']:
    print('==== dst parent', parent)
    run([SRC, '8557736151549395427', DST, parent, '--replace'])
