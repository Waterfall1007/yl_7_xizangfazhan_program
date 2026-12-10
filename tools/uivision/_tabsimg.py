# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
names = {'tab条_井巷','tab条_设备','tab条_人员','tab条'}
for p in [r'Assets\UIPerfabs\人员panel.prefab', r'Assets\UIPerfabs\视频panel.prefab', r'Assets\UIPerfabs\环境panel.prefab']:
    docs, order = PT.parse(p)
    goname = {}
    for fid in order:
        cls, txt = docs[fid]
        if cls == '1':
            m = re.search(r'm_Name: (.*)', txt)
            if m: goname[fid] = m.group(1).strip()
    tgt = {fid for fid, n in goname.items() if n in names}
    for fid in order:
        cls, txt = docs[fid]
        if cls != '114': continue
        mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
        if not mg or mg.group(1) not in tgt: continue
        sp = re.search(r'm_Sprite: \{[^}]*guid: (\w+), type: 3', txt)
        print(p.split('\\')[-1], '|', goname[mg.group(1)], '|', sp.group(1) if sp else 'none')
