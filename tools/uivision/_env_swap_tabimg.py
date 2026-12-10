# -*- coding: utf-8 -*-
import re
p = r'Assets\UIPerfabs\环境panel.prefab'
raw = open(p, encoding='utf-8', errors='replace').read()
# swap sprites of the two tab bar Images (by GameObject name lookup)
parts = re.split(r'(?m)^(?=--- !u!)', raw)
names = {}
for i, blk in enumerate(parts):
    if re.match(r'--- !u!1 &', blk):
        m = re.search(r'm_Name: (.*)', blk)
        if m: names[i] = m.group(1).strip().strip('"')
go_idx = {}
for i, blk in enumerate(parts):
    if re.match(r'--- !u!1 &', blk):
        go_idx[re.search(r'--- !u!1 &(\d+)', blk).group(1)] = i
want = {'tab条_设备': '99789c8605e7382e8a9cc75c5d53e26c', 'tab条_井巷': '536863db914b7db1e041b43386e7bb4c'}
gofid = {names[i]: re.search(r'--- !u!1 &(\d+)', parts[i]).group(1) for i in names}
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
print('swapped', n)
open(p, 'w', encoding='utf-8', newline='').write(''.join(parts))
