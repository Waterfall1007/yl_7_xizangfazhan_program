# -*- coding: utf-8 -*-
import sys, runpy
TOOL = r'tools\uivision\set_text.py'
for tr in ['6000000000038302034','6000000000323839034']:
    old = sys.argv[:]
    sys.argv = [TOOL, r'Assets\UIPerfabs\环境panel.prefab', '--node', tr, '--text', '']
    try:
        runpy.run_path(TOOL, run_name='__main__')
    except SystemExit as e:
        pass
    finally:
        sys.argv = old
