# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
p = r'Assets\UIPerfabs\环境panel.prefab'
docs, order = PT.parse(p)
def name_of(go): 
    t = docs.get(go)
    if not t: return '?'
    m = re.search(r'm_Name: (.*)', t[1])
    if not m: return '?'
    n = m.group(1).strip().strip('"')
    if n.startswith('\\u'):
        try: n = n.encode().decode('unicode_escape')
        except Exception: pass
    return n
tr2go = {}
for fid in order:
    cls, txt = docs[fid]
    if cls == '4':
        mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
        if mg: tr2go[fid] = mg.group(1)
def nm_tr(tr):
    if tr in tr2go: return name_of(tr2go[tr])
    return 'go:'+name_of(tr)
for fid in order:
    cls, txt = docs[fid]
    if 'm_MethodName: SetActive' not in txt: continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
    owner = name_of(mg.group(1)) if mg else '?'
    tgt = re.search(r'm_Target: \{fileID: (\d+)\}', txt).group(1)
    print('owner=%-8s fid=%-20s target-> %s' % (owner, mg.group(1) if mg else '-', nm_tr(tgt)))
