# -*- coding: utf-8 -*-
import sys, re, io
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
for PREF in [r'Assets\UIPerfabs\视频panel.prefab']:
    docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
    text = io.open(PREF, encoding='utf-8').read()
    def gname(go):
        d = g.get(go)
        return d.get('name') if isinstance(d, dict) else '?'
    print('=====', PREF.split(chr(92))[-1])
    for m in re.finditer(r'^--- !u!114 &(\d+)\nMonoBehaviour:\n((?:.*\n)*?)(?=^--- |\Z)', text, re.M):
        body = m.group(2)
        flds = re.findall(r'\n  (\w+): \{fileID: (\d+)\}', body)
        tgts = [v for k, v in flds if v != '0' and (v in g)]
        # only show if it references a GO that has children (a template)
        interesting = [v for v in tgts if v in g]
        if not interesting:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        scr = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]{8})', body)
        print('comp %s script=%s on %s(%s)' % (m.group(1), scr.group(1) if scr else '?', go.group(1) if go else '?', gname(go.group(1))))
        for k, v in flds:
            if v != '0' and v in g:
                print('    %-18s -> GO %s %s' % (k, v, gname(v)))
