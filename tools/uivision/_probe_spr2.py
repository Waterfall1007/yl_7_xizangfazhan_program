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


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


for rt in (1140816438848468473, 359225031404305582, 1247260492106049451,
           1247260492251749323, 1247260492280182377):
    go = gid(field(segs[rt][1], 'm_GameObject'))
    for c in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[go][1])]:
        cls, b = segs[c]
        if cls == 114:
            print(rt, 'comp', c, 'sprite:', field(b, 'm_Sprite'), '| color', field(b, 'm_Color'),
                  '| hasfont', 'm_FontData' in b)
