# -*- coding: utf-8 -*-
"""Print parent chain + rect + serie center/radius for every XCharts chart comp."""
import io
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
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


name, go_of_rt, rt_of_go, parent, ap, size, anc, piv = {}, {}, {}, {}, {}, {}, {}, {}
for i, (cls, b) in segs.items():
    if cls == 1:
        name[i] = dec(f(b, 'm_Name'))
    if cls == 224:
        go = gid(f(b, 'm_GameObject'))
        go_of_rt[i] = go
        rt_of_go[go] = i
        ap[i] = f(b, 'm_AnchoredPosition')
        size[i] = f(b, 'm_SizeDelta')
        anc[i] = (f(b, 'm_AnchorMin'), f(b, 'm_AnchorMax'))
        piv[i] = f(b, 'm_Pivot')
        parent[i] = gid(f(b, 'm_Father'))
father = {}
for i, (cls, b) in segs.items():
    if cls == 1:
        father[i] = gid(f(b, 'm_Father'))


def path(go):
    out = []
    cur = go
    while cur and cur in name:
        out.append(name[cur])
        cur = father.get(cur, 0)
    return ' / '.join(reversed(out))


for i, (cls, b) in segs.items():
    if cls != 114 or 'm_Series:' not in b:
        continue
    go = gid(f(b, 'm_GameObject'))
    print('### comp', i, '->', path(go))
    rt = rt_of_go.get(go)
    print('    rt', rt, 'ap', ap.get(rt), 'size', size.get(rt), 'anchor', anc.get(rt), 'pivot', piv.get(rt))
    # first serie block only
    j = b.find('    - m_Show:')
    blk = b[j:j + 9000] if j >= 0 else ''
    typ = re.search(r'\n      m_Type: (\d+)', blk)
    nm = re.search(r'\n      m_Name: ([^\n]*)', blk)
    cen = re.search(r'\n      m_Center:\n((?:      - [^\n]*\n)+)', blk)
    rad = re.search(r'\n      m_Radius:\n((?:      - [^\n]*\n)+)', blk)
    print('    serie type', typ.group(1) if typ else '?', 'name', dec(nm.group(1)) if nm else '?')
    print('    center', [x.strip('- ').strip() for x in cen.group(1).strip().split('\n')] if cen else '-')
    print('    radius', [x.strip('- ').strip() for x in rad.group(1).strip().split('\n')] if rad else '-')
    print()
