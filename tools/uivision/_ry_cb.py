# -*- coding: utf-8 -*-
import sys, re, io
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def dump(pf, script):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    text = io.open(pf, encoding='utf-8').read()
    for m in re.finditer(r'^--- !u!114 &(\d+)\nMonoBehaviour:\n((?:.*\n)*?)(?=^--- |\Z)', text, re.M):
        body = m.group(2)
        s = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]{8})', body)
        if not s or s.group(1) != script:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        gn = g.get(go.group(1), {}).get('name') if go else '?'
        print('== comp', m.group(1), 'go', go.group(1) if go else '?', '(', gn, ')')
        for k, v in re.findall(r'\n  (\w+): (\{[^}]*\}|\S+)', body):
            if k == 'm_GameObject':
                continue
            print('   %-20s %s' % (k, v))
for pf in [r'Assets\UIPerfabs\环境panel.prefab']:
    dump(pf, '30649d3a')
