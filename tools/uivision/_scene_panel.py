# -*- coding: utf-8 -*-
import re
s = open('Assets/XiZang/Scenes/xz.unity', encoding='utf-8', errors='ignore').read()
docs = {}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)\n(.*?)(?=\n--- !u!|\Z)', s, re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))
def n(go):
    d = docs.get(go)
    if not d: return '?'
    m = re.search(r'm_Name: (.*)', d[1])
    return m.group(1) if m else '?'
def tr_of(go):
    for fid, (cls, body) in docs.items():
        if cls == '224' and re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
            return fid
    return None
targets = [go for go,(cls,b) in docs.items() if cls=='1' and re.search(r'm_Name: .*(人员|person|Person)', b)]
for go in targets[:10]:
    tr = tr_of(go)
    print('GO', go, n(go), 'tr', tr)
    # up
    cur, seen = tr, 0
    while cur and seen < 8:
        b = docs[cur][1]
        f = re.search(r'm_Father: \{fileID: (\d+)\}', b)
        ftr = f.group(1) if f else '0'
        if ftr == '0': break
        fb = docs[ftr][1]
        fgo = re.search(r'm_GameObject: \{fileID: (\d+)\}', fb)
        ro = re.search(r'm_RootOrder: (\d+)', fb)
        print('   ^ parent tr', ftr, n(fgo.group(1)) if fgo else '?', 'rootOrder', ro.group(1) if ro else '?')
        cur = ftr; seen += 1
