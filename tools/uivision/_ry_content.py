# -*- coding: utf-8 -*-
import sys, runpy, os
sys.path.insert(0, r'tools\uivision')
PREF = r'Assets\UIPerfabs\环境panel.prefab'
def run(script, *a):
    sys.argv = [script] + [str(x) for x in a]
    try:
        runpy.run_path(os.path.join(r'tools\uivision', script), run_name='__main__')
    except SystemExit as e:
        if e.code not in (0, None): print('!!', script, e.code)
import apply_rect as A
_d, _g, t, rows, _r = A.layout(PREF, 3096, 1204)
rows_hits = [f for f in t if rows.get(f, {}).get('name') == 'RYItem']
for h in rows_hits:
    for c in t[h]['children']:
        for k in t[c]['children']:
            if rows[k]['name'] == 'Text':
                print('reset text of', k, repr(rows[k].get('text')))
                run('set_text.py', PREF, '--node', k, '--text', '')
# verify content of module and its own filter buttons
print('--- 设备列表 直接子节点（环境自己的内容）---')
for c in t['4558556250530731692']['children']:
    print('  %-14s %-28s act=%s' % (rows[c]['name'], '', ''))
print('--- Changebuttons (1) ---')
for c in t['7228299191644053991']['children']:
    print('  %-12s' % rows[c]['name'])
print('--- 设备列表/Changebuttons (环境自己的 状态/类型/区域) ---')
cb = [c for c in t['4558556250530731692']['children'] if rows[c]['name'] == 'Changebuttons'][0]
print('  ', cb, [rows[k]['name'] for k in t[cb]['children']])
