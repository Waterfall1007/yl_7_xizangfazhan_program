# -*- coding: utf-8 -*-
import re
p = r'Assets\UIPerfabs\环境panel.prefab'
raw = open(p, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
names = {}
for blk in parts:
    if re.match(r'--- !u!1 &', blk):
        m = re.search(r'm_Name: (.*)', blk)
        if m: names[re.search(r'--- !u!1 &(\d+)', blk).group(1)] = m.group(1).strip().strip('"')
gofid = {}
for i, blk in enumerate(parts):
    if re.match(r'--- !u!1 &', blk):
        fid = re.search(r'--- !u!1 &(\d+)', blk).group(1)
        if fid in names: gofid[names[fid]] = fid
want = {'tab条_井巷': '99789c8605e7382e8a9cc75c5d53e26c', 'tab条_设备': '536863db914b7db1e041b43386e7bb4c'}
n = 0
for i, blk in enumerate(parts):
    if not re.match(r'--- !u!114 &', blk): continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
    if not mg: continue
    for nm, guid in want.items():
        if mg.group(1) == gofid.get(nm):
            nb = re.sub(r'(m_Sprite: \{fileID: -?\d+, guid: )\w+', r'\g<1>' + guid, blk)
            if nb != blk:
                parts[i] = nb; n += 1
open(p, 'w', encoding='utf-8', newline='').write(''.join(parts))
print('reverted', n)
