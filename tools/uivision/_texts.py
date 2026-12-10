# -*- coding: utf-8 -*-
"""List all Text components with text, absolute position and parent chain."""
import io, re, sys

path = sys.argv[1]
raw = io.open(path, encoding='utf-8', errors='replace').read()
B = {}
for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
    B[m.group(2)] = (int(m.group(1)), m.group(3))
names = {g: re.search(r'm_Name: (.*)', b).group(1).strip() for g, (c, b) in B.items() if c == 1}
go_tr, tr_go, par, ap_of = {}, {}, {}, {}
for g, (c, b) in B.items():
    if c in (4, 224):
        gm = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
        fm = re.search(r'm_Father: \{fileID: (\d+)\}', b)
        am = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', b)
        if gm:
            go_tr[gm.group(1)] = g
            tr_go[g] = gm.group(1)
        par[g] = fm.group(1) if fm else '0'
        ap_of[g] = (float(am.group(1)), float(am.group(2))) if am else (0.0, 0.0)


def dec(s):
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('utf-8').decode('unicode_escape') if '\\u' in s else s


def absap(tr):
    x = y = 0.0
    t = tr
    while t and t != '0':
        x += ap_of.get(t, (0, 0))[0]
        y += ap_of.get(t, (0, 0))[1]
        t = par.get(t, '0')
    return x, y


def pathof(tr):
    out, t = [], tr
    while t and t != '0':
        out.append(dec(names.get(tr_go.get(t), '?')))
        t = par.get(t, '0')
    return '/'.join(reversed(out))


for g, (c, b) in B.items():
    if c != 114 or 'm_Text:' not in b:
        continue
    txt = dec(re.search(r'm_Text: (.*)', b).group(1))
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)
    tr = go_tr.get(go)
    x, y = absap(tr)
    act = re.search(r'm_IsActive: (\d)', B[go][1])
    print('%-62s act=%s abs=(%.1f,%.1f)  "%s"' % (pathof(tr), act.group(1) if act else '?', x, y, txt))
