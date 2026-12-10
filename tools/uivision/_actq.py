# -*- coding: utf-8 -*-
"""Print act + key rect for GameObjects whose name matches any given substring."""
import io, re, sys

path = sys.argv[1]
pats = sys.argv[2:]
raw = io.open(path, encoding='utf-8', errors='replace').read()
B = {}
for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
    B[m.group(2)] = (int(m.group(1)), m.group(3))
names = {g: re.search(r'm_Name: (.*)', b).group(1).strip() for g, (c, b) in B.items() if c == 1}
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


for g, nm in names.items():
    dec = nm.encode('utf-8').decode('unicode_escape') if '\\u' in nm else nm
    if not any(p in dec for p in pats):
        continue
    tr = go_tr.get(g)
    b = B[g][1]
    act = re.search(r'm_IsActive: (\d)', b)
    rt = B.get(tr, (0, ''))[1]
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
    sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
    print('%-46s act=%s ap=(%s,%s) sd=(%s,%s)' % (
        pathof(tr), act.group(1) if act else '?',
        ap.group(1) if ap else '?', ap.group(2) if ap else '?',
        sd.group(1) if sd else '?', sd.group(2) if sd else '?'))
