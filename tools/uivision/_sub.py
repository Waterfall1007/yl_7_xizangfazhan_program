# -*- coding: utf-8 -*-
"""Dump the subtree of a node by name (positions/sizes relative to it)."""
import io
import re
import sys

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
TARGET = sys.argv[1] if len(sys.argv) > 1 else '指南针 (1)'

t = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', t))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
    segs[int(m.group(2))] = (int(m.group(1)), t[m.end():end])


def f(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if s is None:
        return ''
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')][:2]


name = {i: dec(f(b, 'm_Name')) for i, (cls, b) in segs.items() if cls == 1}
owner, ap, size, kids, act = {}, {}, {}, {}, {}
for i, (cls, b) in segs.items():
    if cls == 224:
        owner[i] = gid(f(b, 'm_GameObject'))
        ap[i] = vec(f(b, 'm_AnchoredPosition'))
        size[i] = vec(f(b, 'm_SizeDelta'))
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        kids[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]
for i, (cls, b) in segs.items():
    if cls == 1:
        act[i] = f(b, 'm_IsActive') == '1'

root = [r for r, o in owner.items() if name.get(o) == TARGET][0]


def dump(node, depth, ox, oy):
    for c in kids.get(node, []):
        go = owner.get(c)
        cx, cy = ox + ap[c][0], oy + ap[c][1]
        w, h = size[c]
        print('%s%-18s rt=%-20d ap=(%.1f, %.1f) size=(%.1f, %.1f) act=%d span x %.1f..%.1f y %.1f..%.1f'
              % ('  ' * depth, name.get(go, '?'), c, ap[c][0], ap[c][1], w, h, act.get(go, 1),
                 cx - abs(w) / 2, cx + abs(w) / 2, cy - abs(h) / 2, cy + abs(h) / 2))
        dump(c, depth + 1, cx, cy)


print('root', TARGET, 'rt', root, 'ap', ap[root], 'size', size[root])
dump(root, 1, 0.0, 0.0)
