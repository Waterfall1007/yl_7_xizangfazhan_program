# -*- coding: utf-8 -*-
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])

T = '\\u62A5\\u8B66\\u7C7B\\u578B\\u7EDF\\u8BA1'
for sid in (1247260491505665654,):
    b = segs[sid][1]
    for m in re.finditer(re.escape(T), b):
        print('--- offset', m.start())
        print(b[max(0, m.start() - 700):m.start() + 200])
