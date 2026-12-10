# -*- coding: utf-8 -*-
import sys, re, io
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
text = io.open(PREF, encoding='utf-8').read()
def gname(go):
    d = g.get(go)
    return d.get('name') if isinstance(d, dict) else '?'
for m in re.finditer(r'^--- !u!114 &(\d+)\nMonoBehaviour:\n((?:.*\n)*?)(?=^--- |\Z)', text, re.M):
    body = m.group(2)
    if not re.search(r'\n  (items?|itemparent|prefab|tpl|template)[A-Za-z_]*:', body):
        continue
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
    scr = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]{8})', body)
    flds = re.findall(r'\n  (\w+): \{fileID: (\d+)\}', body)
    print('comp %s script=%s go=%s(%s)' % (m.group(1), scr.group(1) if scr else '?', go.group(1) if go else '?', gname(go.group(1)) if go else '?'))
    for k, v in flds:
        if v == '0':
            continue
        where = 'transform' if v in t else ('GO' if v in g else 'MISSING')
        nm = rows[v]['name'] if v in t else gname(v)
        print('    %-16s -> %s  [%s] %s' % (k, v, where, nm))
