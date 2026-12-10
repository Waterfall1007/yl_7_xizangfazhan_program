# -*- coding: utf-8 -*-
import io, re, json, sys
gi = json.load(open(r'tools\uivision\out\guid_index.json', encoding='utf-8'))
for pf in [r'Assets\UIPerfabs\环境panel.prefab', r'Assets\UIPerfabs\人员panel.prefab', r'Assets\UIPerfabs\视频panel.prefab']:
    t = io.open(pf, encoding='utf-8').read()
    bad = {}
    for m in re.finditer(r'm_Sprite: \{fileID: 21300000, guid: ([0-9a-f]{32})', t):
        g = m.group(1)
        if g not in gi:
            bad[g] = bad.get(g, 0) + 1
    print(pf.split('\\')[-1], 'unresolved sprite guids:', bad if bad else 'none')
