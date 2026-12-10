# -*- coding: utf-8 -*-
import re
s = open('Assets/XiZang/Scenes/xz.unity', encoding='utf-8', errors='ignore').read()
docs = {}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)\n(.*?)(?=\n--- !u!|\Z)', s, re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))
pat = re.compile('|'.join(['\\\\u906E\\\\u7F69', 'Mask', 'mask', '\\u906E\\u7F69']))
for go,(cls,b) in docs.items():
    if cls != '1': continue
    m = re.search(r'm_Name: (.*)', b)
    if not m: continue
    name = m.group(1)
    if pat.search(name):
        act = re.search(r'm_IsActive: (\d)', b)
        print('GO %-14s %-30s act=%s' % (go, name, act.group(1) if act else '?'))
