# -*- coding: utf-8 -*-
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = txt[m.end():end]

for sid in (2570354645188456414, 5906136643506668305, 607352364853558278,
            2515056256400453938, 850985620884603448):
    b = segs[sid]
    fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
    fdb = fd.group(1) if fd else '(none)'
    print(sid, 'size=', re.search(r'm_FontSize: (\d+)', fdb).group(1),
          'align=', re.search(r'm_Alignment: (\d+)', fdb).group(1))
