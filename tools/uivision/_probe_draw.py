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


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')]


GUID2PATH = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.png.meta'):
            p = os.path.join(root, f[:-5])
            try:
                g = re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)
                GUID2PATH[g] = p
            except Exception:
                pass

for rt in (1140816438848468473, 1247260492106049451, 1247260491505665652,
           1247260493018113226):
    go = gid(field(segs[rt][1], 'm_GameObject'))
    name = field(segs[go][1], 'm_Name')
    print('--- rt', rt, 'go', go, name, 'size', vec(field(segs[rt][1], 'm_SizeDelta')))
    for c in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[go][1])]:
        cls, b = segs[c]
        if cls == 114:
            sp = field(b, 'm_Sprite')
            g = re.search(r'guid: (\w+)', sp or '')
            print('   comp', c, 'script', field(b, 'm_Script'), 'sprite', sp,
                  'path', GUID2PATH.get(g.group(1)) if g else None)
