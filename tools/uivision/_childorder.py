# -*- coding: utf-8 -*-
"""Print the real m_Children order (draw order) of a named GameObject."""
import io, re, sys

path, parent_name = sys.argv[1], sys.argv[2]
raw = io.open(path, encoding='utf-8', errors='replace').read()
B = {}
for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
    B[m.group(2)] = (int(m.group(1)), m.group(3))
names = {g: re.search(r'm_Name: (.*)', b).group(1).strip() for g, (c, b) in B.items() if c == 1}
go_tr, tr_go = {}, {}
for g, (c, b) in B.items():
    if c in (4, 224):
        gm = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
        if gm:
            go_tr[gm.group(1)] = g
            tr_go[g] = gm.group(1)


def dec(s):
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('utf-8').decode('unicode_escape') if '\\u' in s else s


target = None
for g, (c, b) in B.items():
    if c == 1 and dec(names.get(g, '')) == parent_name:
        target = go_tr.get(g)
        break
if target is None:
    print('not found')
    sys.exit()
tr = B[target][1]
kids = re.findall(r'\{fileID: (\d+)\}', re.search(r'm_Children:(.*?)(?=\n  m_Father|\Z)', tr, re.S).group(1))
print('m_Children of %s (first = drawn behind):' % parent_name)
for i, k in enumerate(kids):
    go = tr_go.get(k)
    nm = dec(names.get(go, '?')) if go else '?'
    act = re.search(r'm_IsActive: (\d)', B[go][1]).group(1) if go else '?'
    print('  %2d  %-32s act=%s' % (i, nm, act))
