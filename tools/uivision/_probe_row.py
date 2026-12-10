# -*- coding: utf-8 -*-
import io
import os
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


LIST = 2223224109449123471
b = segs[LIST][1]
seg = b.split('m_Children:')[1].split('m_Father')[0]
kids = [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg)]
print('list children:', kids)
for ch in kids:
    go = gid(field(segs[ch][1], 'm_GameObject'))
    name = field(segs[go][1], 'm_Name')
    print(' child', ch, 'go', go, name)
    # look for content
    for cc in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[go][1])]:
        cls, cb = segs[cc]
        if cls == 224:
            seg2 = cb.split('m_Children:')[1].split('m_Father')[0]
            rows = [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg2)]
            print('   rt', cc, 'kids', len(rows), rows[:3])
            for r in rows[:1]:
                rg = gid(field(segs[r][1], 'm_GameObject'))
                print('     row', r, 'go', rg, field(segs[rg][1], 'm_Name'))
                for rc in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[rg][1])]:
                    if 'm_Sprite' in segs[rc][1]:
                        print('       sprite', field(segs[rc][1], 'm_Sprite'),
                              'color', field(segs[rc][1], 'm_Color'))
