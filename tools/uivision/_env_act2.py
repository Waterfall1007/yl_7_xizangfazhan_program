# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, order = PT.parse(PREF)
gos, trs = PT.build(docs)
want = {'1004356826531810907': '1', '4558556250530731692': '0'}   # transform fid -> active
go_fids = {trs[t]['go']: v for t, v in want.items()}
raw = open(PREF, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
n = 0
for i, blk in enumerate(parts):
    if not re.match(r'--- !u!1 &', blk): continue
    fid = re.search(r'--- !u!1 &(\d+)', blk).group(1)
    if fid in go_fids:
        nb = re.sub(r'm_IsActive: \d', 'm_IsActive: ' + go_fids[fid], blk)
        if nb != blk:
            parts[i] = nb; n += 1
            print('set', re.search(r'm_Name: .*', blk).group(0), '->', go_fids[fid])
open(PREF, 'w', encoding='utf-8', newline='').write(''.join(parts))
print('changed', n)
