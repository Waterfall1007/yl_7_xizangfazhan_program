# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r'tools\uivision')
import prefab_tree as PT
p = r'Assets\UIPerfabs\环境panel.prefab'
docs, order = PT.parse(p)
tr2go = {}; names = {}
for fid in order:
    cls, txt = docs[fid]
    if cls == '1':
        m = re.search(r'm_Name: (.*)', txt)
        if m:
            n = m.group(1).strip().strip('"')
            try: n = n.encode().decode('unicode_escape') if '\\u' in n else n
            except Exception: pass
            names[fid] = n
    if cls == '4':
        mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
        if mg: tr2go[fid] = mg.group(1)
def nm(x):
    if x in tr2go: return names.get(tr2go[x], '?')
    return 'GO:'+names.get(x, '?')
for fid in order:
    cls, txt = docs[fid]
    if 'm_MethodName: SetActive' not in txt: continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', txt)
    owner = names.get(mg.group(1), '?') if mg else '?'
    calls = re.findall(r'm_Target: \{fileID: (\d+)\}.*?m_BoolArgument: (\d)', txt, re.S)
    print(owner, '=>', [ (nm(t), b) for t, b in calls ])
