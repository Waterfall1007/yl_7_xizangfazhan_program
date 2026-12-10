# -*- coding: utf-8 -*-
"""Print all component bodies (full) for a given GO id."""
import re, io, sys

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
GO = int(sys.argv[1])
ONLY = sys.argv[2] if len(sys.argv) > 2 else None

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [(m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]) for k, m in enumerate(ms)]

for hdr, body in segs:
    m = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', body)
    if not m or int(m.group(1)) != GO:
        continue
    if ONLY and ONLY not in body:
        continue
    print('=====', hdr.strip())
    print(body)
