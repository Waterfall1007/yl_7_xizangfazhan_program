# -*- coding: utf-8 -*-
import re
p = r'Assets\UIPerfabs\环境panel.prefab'
raw = open(p, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
names = {}
for i, blk in enumerate(parts):
    if re.match(r'--- !u!1 &', blk):
        m = re.search(r'm_Name: (.*)', blk)
        if m: names[re.search(r'--- !u!1 &(\d+)', blk).group(1)] = m.group(1).strip().strip('"')
by_name = {v: k for k, v in names.items()}
targets = {'7988863169169937682': '1', '8474127706690539981': '0'}
n = 0
for i, blk in enumerate(parts):
    if 'isSelectedState' not in blk: continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
    if not mg or mg.group(1) not in targets: continue
    nb = re.sub(r'isSelectedState: \d', 'isSelectedState: ' + targets[mg.group(1)], blk)
    if nb != blk:
        parts[i] = nb; n += 1
        print('set', names.get(mg.group(1)), 'isSelectedState =', targets[mg.group(1)])
print('changed', n)
open(p, 'w', encoding='utf-8', newline='').write(''.join(parts))
