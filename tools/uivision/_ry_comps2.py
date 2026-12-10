# -*- coding: utf-8 -*-
import sys, re, io, os
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
def comps_of_go(pf, goname):
    docs, g, t, rows, root = A.layout(pf, 3096, 1204)
    text = io.open(pf, encoding='utf-8').read()
    for go, d in g.items():
        if isinstance(d, dict) and d.get('name') == goname:
            out = []
            # find GO doc block
            i = text.find('--- !u!1 &' + go + '\n')
            j = text.find('--- !u!', i + 10)
            blk = text[i:j]
            for cid in re.findall(r'component: \{fileID: (\d+)\}', blk):
                k = text.find('--- !u!114 &' + cid + '\n')
                if k < 0:
                    out.append((cid, 'builtin'))
                    continue
                b = text[k:k+800]
                sm = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]{32})', b)
                out.append((cid, sm.group(1) if sm else 'builtin'))
            return go, out
    return None, []
for pf in [r'Assets\UIPerfabs\视频panel.prefab', r'Assets\UIPerfabs\环境panel.prefab']:
    print('====', pf.split(chr(92))[-1])
    for nm in ['DeviceList', 'ContentPanel', 'RYItem', 'ArrowButton', 'Toggle', 'up_bt']:
        go, cs = comps_of_go(pf, nm)
        if go:
            print(' %-14s' % nm, [(c, x[:8]) for c, x in cs])
