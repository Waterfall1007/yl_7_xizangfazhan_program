# -*- coding: utf-8 -*-
"""Print Text component details for given RT ids."""
import io
import re
import sys

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])

for rt in sys.argv[1:]:
    rt = int(rt)
    b = segs[rt][1]
    go = int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b).group(1))
    gob = segs[go][1]
    print('RT %d GO %d' % (rt, go))
    for c in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', gob)]:
        cls, cb = segs.get(c, (0, ''))
        if cls != 114 or 'm_FontData' not in cb:
            continue
        fd = cb[cb.index('m_FontData'):]
        print('  comp', c)
        for ln in fd.split('\n')[:20]:
            if ln.strip():
                print('    ' + ln.strip())
        for ln in cb.split('\n'):
            if ln.strip().startswith('m_Color:') or ln.strip().startswith('m_RaycastTarget') or ln.strip().startswith('m_Enabled'):
                print('    ' + ln.strip())
