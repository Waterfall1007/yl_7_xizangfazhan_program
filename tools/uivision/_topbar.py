# -*- coding: utf-8 -*-
"""Locate the top-bar buttons (看板/收起/消警/复位/指南针) and the right frame extents."""
import io
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
WANT = ('看板', '收起', '消警', '复位', '指南针')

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
owner, ap, size, kids, father = {}, {}, {}, {}, {}
for i, (cls, b) in segs.items():
    if cls == 224:
        owner[i] = gid(f(b, 'm_GameObject'))
        ap[i] = vec(f(b, 'm_AnchoredPosition'))
        size[i] = vec(f(b, 'm_SizeDelta'))
        fm = re.search(r'm_Father: \{fileID: (-?\d+)\}', b)
        father[i] = int(fm.group(1)) if fm else 0
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        kids[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]

go_rt = {o: r for r, o in owner.items()}


def world(rt):
    x = y = 0.0
    cur = rt
    chain = []
    while cur and cur in ap:
        x += ap[cur][0]
        y += ap[cur][1]
        chain.append(name.get(owner.get(cur), '?'))
        cur = father.get(cur, 0)
    return x, y, chain


print('--- candidates ---')
for rt, go in owner.items():
    nm = name.get(go, '')
    if any(w in nm for w in WANT):
        x, y, chain = world(rt)
        print('%-12s rt=%-20d go=%-20d local=%s size=%s world=(%.1f, %.1f)' % (nm, rt, go, ap[rt], size[rt], x, y))
        print('             chain:', ' < '.join(chain[:6]))

print()
print('--- root children ---')
for rt in kids.get(0, []):
    x, y, chain = world(rt)
    print('%-22s rt=%-20d ap=%s size=%s world=(%.1f, %.1f)' % (name.get(owner.get(rt), '?'), rt, ap[rt], size[rt], x, y))
