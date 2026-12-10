# -*- coding: utf-8 -*-
"""Print the GameObject hierarchy of a prefab up to a given depth."""
import re, io, codecs, sys

path = sys.argv[1]
maxd = int(sys.argv[2]) if len(sys.argv) > 2 else 2
raw = io.open(path, encoding='utf-8', errors='replace').read()

blocks = []
for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
    blocks.append((m.group(1), m.group(2), m.group(3)))


def dec(n):
    n = n.strip()
    if len(n) > 1 and n[0] == '"' and n[-1] == '"':
        n = n[1:-1]
        try:
            n = codecs.decode(n, 'unicode_escape')
        except Exception:
            pass
    return n


tr2go, tr2fa, go2tr, gname, gact = {}, {}, {}, {}, {}
for cls, bid, body in blocks:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid
        if f:
            tr2fa[bid] = f.group(1)
    elif cls == '1':
        n = re.search(r'm_Name: (.*)', body)
        a = re.search(r'm_IsActive: (\d)', body)
        if n:
            gname[bid] = dec(n.group(1))
        gact[bid] = a.group(1) if a else '?'

roots = [g for g in go2tr if tr2fa.get(go2tr[g]) in (None, '0')]


def walk(go, d=0):
    if d > maxd:
        return
    print('%s%s  [act=%s]' % ('  ' * d, gname.get(go), gact.get(go)))
    kids = [tr2go[b[1]] for b in blocks if b[0] in ('4', '224')
            and ('m_Father: {fileID: %s}' % go2tr[go]) in b[2]]
    for k in kids:
        if k:
            walk(k, d + 1)


for r in roots:
    walk(r)
