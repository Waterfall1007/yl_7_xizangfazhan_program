# -*- coding: utf-8 -*-
"""Resolve the sprite guids used by Image (2)/Image (3) under RingChart to asset files."""
import io
import os
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
t = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', t))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
    segs[int(m.group(2))] = (int(m.group(1)), t[m.end():end])


def dec(s):
    if s is None:
        return ''
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


name = {i: dec(re.search(r'\n  m_Name: ([^\n]*)', b).group(1)) for i, (c, b) in segs.items() if c == 1}
guids = {}
for i, (c, b) in segs.items():
    if c != 114:
        continue
    go = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b)
    if not go:
        continue
    nm = name.get(int(go.group(1)))
    if nm in ('Image (2)', 'Image (3)'):
        sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', b)
        if sp:
            guids.setdefault(sp.group(2), []).append(nm)
for g, v in guids.items():
    print(g, v)

print('--- resolve ---')
for root, d, files in os.walk('Assets'):
    for fn in files:
        if not fn.endswith('.meta'):
            continue
        p = os.path.join(root, fn)
        try:
            s = io.open(p, encoding='utf-8', errors='replace').read(400)
        except Exception:
            continue
        g = re.search(r'guid: ([0-9a-f]+)', s)
        if g and g.group(1) in guids:
            print(g.group(1), '->', p[:-5])
