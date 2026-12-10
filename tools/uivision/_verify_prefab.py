# -*- coding: utf-8 -*-
"""Sanity check: unique ids, no dangling m_GameObject, segment count."""
import collections
import io
import re

for P in (r'Assets\UIPerfabs\环境panel.prefab',):
    t = io.open(P, encoding='utf-8', errors='replace').read()
    ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', t))
    ids = [int(m.group(2)) for m in ms]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    gos, bad = set(), []
    for k, m in enumerate(ms):
        end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
        b = t[m.end():end]
        if int(m.group(1)) == 1:
            gos.add(int(m.group(2)))
        for g in re.findall(r'm_GameObject: \{fileID: (-?\d+)\}', b):
            if int(g) and int(g) not in gos:
                bad.append(int(g))
    print(P.split('\\')[-1], 'segments', len(ms), 'GOs', len(gos),
          'dup', dup[:3], 'dangling', sorted(set(bad))[:5])
