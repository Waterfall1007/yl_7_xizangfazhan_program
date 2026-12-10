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

CH = 4472692129991672076
cls, b = segs[CH]
print('class', cls, 'has m_XAxes', 'm_XAxes' in b, 'len', len(b))
for m in re.finditer(r'm_SplitLine:', b):
    print('---- offset', m.start())
    print(repr(b[m.start():m.start() + 260]))
print('=== legend/ring check')
for i in (1247260491505665654,):
    b2 = segs[i][1]
    for pat in ('m_Center:', 'm_Radius:', 'm_Align: 5', 'm_ItemWidth', 'm_ItemGap', 'm_Bottom: -70'):
        print(pat, '->', b2.count(pat))
    s = b2.index('  m_Legends:')
    e = b2.index('  m_Tooltips:')
    print('legend block len', e - s)
    print(repr(b2[s:s + 700]))
