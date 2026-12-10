# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
p = r'Assets\UIPerfabs\环境panel.prefab'
docs, order = PT.parse(p)
# map transform fid -> GO name
gname = {}; tr2go = {}
for fid in order:
    cls, txt = docs[fid]
    if cls == '1':
        m = re.search(r'm_Name: (.*)', txt)
        if m: gname[fid] = m.group(1).strip()
    if cls == '4':
        mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
        if mg: tr2go[fid] = mg.group(1)
def nm_tr(tr):
    go = tr2go.get(tr)
    return gname.get(go, '?')
for fid in order:
    cls, txt = docs[fid]
    if 'm_MethodName: SetActive' not in txt: continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
    owner = gname.get(mg.group(1), '?') if mg else '?'
    args = re.findall(r'm_BoolArgument: (\d)', txt)
    tgt = re.search(r'm_Target: \{fileID: (\d+)\}', txt).group(1)
    print('owner=%-20s targetTR=%-22s -> %-14s bool=%s' % (owner, tgt, nm_tr(tgt), args))
