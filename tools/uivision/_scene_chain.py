# -*- coding: utf-8 -*-
import re, sys
s = open('Assets/XiZang/Scenes/xz.unity', encoding='utf-8', errors='ignore').read()
docs = {}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)\n(.*?)(?=\n--- !u!|\Z)', s, re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))

def name_of(go):
    d = docs.get(go)
    if not d: return '?'
    m = re.search(r'm_Name: (.*)', d[1])
    return m.group(1) if m else '?'

def tr_of_go(go):
    for fid, (cls, body) in docs.items():
        if cls in ('4', '224') and re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
            return fid, cls
    return None, None

def chain(go):
    out = []
    seen = 0
    while go and seen < 20:
        tr, cls = tr_of_go(go)
        out.append('%s(%s) tr=%s' % (name_of(go), cls, tr))
        if not tr: break
        f = re.search(r'm_Father: \{fileID: (\d+)\}', docs[tr][1])
        ftr = f.group(1) if f else '0'
        if ftr == '0': break
        fgo = re.search(r'm_GameObject: \{fileID: (\d+)\}', docs[ftr][1])
        go = fgo.group(1) if fgo else None
        seen += 1
    return ' <- '.join(out)

for go in ('260990184', '764315047'):
    print(name_of(go), ':', chain(go))
    tr, _ = tr_of_go(go)
    if tr:
        b = docs[tr][1]
        for k in ('m_AnchorMin', 'm_AnchorMax', 'm_SizeDelta', 'm_AnchoredPosition'):
            mm = re.search(r'%s: \{[^}]*\}' % k, b)
            if mm: print('   ', mm.group(0))
