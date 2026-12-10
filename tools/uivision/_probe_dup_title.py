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


TARGET = '\\u62A5\\u8B66\\u7C7B\\u578B\\u7EDF\\u8BA1'   # 报警类型统计
hits = []
for sid, (cls, b) in segs.items():
    if cls == 114 and TARGET in b:
        go = gid(field(b, 'm_GameObject'))
        fs = re.search(r'm_FontSize: (\d+)', b)
        al = re.search(r'm_Alignment: (\d+)', b)
        col = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', b)
        hits.append((sid, go, fs.group(1) if fs else '?', al.group(1) if al else '?',
                     col.groups() if col else None))
for h in hits:
    print('text comp', h[0], 'go', h[1], 'fs', h[2], 'al', h[3], 'color', h[4])

# which RTs point at those GOs, and who are their parents
for sid, go, *_ in hits:
    for rt, (cls, b) in segs.items():
        if cls == 224 and gid(field(b, 'm_GameObject')) == go:
            print('  rt', rt, 'father', field(b, 'm_Father'), 'ap', field(b, 'm_AnchoredPosition'),
                  'size', field(b, 'm_SizeDelta'))
            father = gid(field(b, 'm_Father'))
            if father:
                fgo = gid(field(segs[father][1], 'm_GameObject'))
                print('     father go', fgo, field(segs[fgo][1], 'm_Name'))
