# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
for p in [r'Assets\UIPerfabs\环境panel.prefab', r'Assets\UIPerfabs\视频panel.prefab']:
    docs, order = PT.parse(p)
    for fid in order:
        cls, txt = docs[fid]
        if 'm_PersistentCalls' in txt and 'm_MethodName' in txt:
            m = re.search(r'm_MethodName: (\S*)', txt)
            tgt = re.search(r'm_Target: \{fileID: (\d+)\}', txt)
            print(p.split('\\')[-1], fid, '| method:', m.group(1) if m else '?', '| target:', tgt.group(1) if tgt else '0')
