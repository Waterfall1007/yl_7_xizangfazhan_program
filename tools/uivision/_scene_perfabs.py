# -*- coding: utf-8 -*-
import re
s = open('Assets/XiZang/Scenes/xz.unity', encoding='utf-8', errors='ignore').read()
docs = {}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)\n(.*?)(?=\n--- !u!|\Z)', s, re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))
name = lambda go: (re.search(r'm_Name: (.*)', docs[go][1]) or [None,'?'])[1] if go in docs else '?'
# Perfabs transform
perf = '1345893523'
body = docs[perf][1]
print('Perfabs children:')
for m in re.finditer(r'- \{fileID: (-?\d+)\}', body):
    c = m.group(1)
    if c not in docs: continue
    cb = docs[c][1]
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', cb)
    ro = re.search(r'm_RootOrder: (\d+)', cb)
    print('  tr %-12s rootOrder=%-3s %s' % (c, ro.group(1) if ro else '?', name(go.group(1)) if go else '?'))
