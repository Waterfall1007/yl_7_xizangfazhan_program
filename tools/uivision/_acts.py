# -*- coding: utf-8 -*-
"""Print name/path/active for every GameObject under a named subtree."""
import io, re, sys

path, root_name = sys.argv[1], sys.argv[2]
raw = io.open(path, encoding='utf-8', errors='replace').read()
B = {}
for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
    B[m.group(2)] = (int(m.group(1)), m.group(3))
names = {}
for g, (c, b) in B.items():
    if c == 1:
        names[g] = re.search(r'm_Name: (.*)', b).group(1).strip()
go_tr, tr_go, par = {}, {}, {}
for g, (c, b) in B.items():
    if c in (4, 224):
        gm = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
        fm = re.search(r'm_Father: \{fileID: (\d+)\}', b)
        if gm:
            go_tr[gm.group(1)] = g
            tr_go[g] = gm.group(1)
        par[g] = fm.group(1) if fm else '0'


def pathof(tr):
    out, t = [], tr
    while t and t != '0':
        out.append(names.get(tr_go.get(t), '?'))
        t = par.get(t, '0')
    return '/'.join(reversed(out))


root = None
for g, (c, b) in B.items():
    if c == 1 and root_name in names.get(g, ''):
        root = go_tr.get(g)
        break
if root is None:
    print('not found', root_name)
    sys.exit()

# descendants
order = []
def walk(tr):
    order.append(tr)
    for t, f in par.items():
        if f == tr:
            walk(t)
walk(root)
for tr in order:
    go = tr_go.get(tr)
    b = B.get(go, (0, ''))[1]
    act = re.search(r'm_IsActive: (\d)', b)
    print('%-72s act=%s' % (pathof(tr), act.group(1) if act else '?'))
