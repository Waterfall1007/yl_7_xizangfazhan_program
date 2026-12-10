# -*- coding: utf-8 -*-
import sys, io, re
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
# 找两个模板行里的 Text 组件
targets = []
for tr in ['6000000000038302005', '6000000000323839005']:
    for c in t[tr]['children']:
        for c2 in t[c]['children']:
            if rows[c2]['name'] == 'Text':
                targets.append(c2)
print('text nodes', targets)
changed = 0
for tr in targets:
    go = t[tr]['go']
    # 找到挂在 Text 节点上的 Text 组件
    cands = [fid for fid, (cls, body) in docs.items() if cls == "MonoBehaviour" and go in body]
    for fid in cands:
        cls, body = docs[fid]
        txt = A.texts.get(fid) if hasattr(A, 'texts') else None
    for fid in cands:
        body = docs[fid][1]
        if 'm_FontSize' in body:
            nb = re.sub(r'm_FontSize: [0-9.]+', 'm_FontSize: 20', body)
            nb = re.sub(r'm_FontStyle: \d+', 'm_FontStyle: 1', nb)
            if nb != body:
                docs[fid] = (docs[fid][0], nb)
                changed += 1
print('changed', changed)
# 写回
A.save(PREF, docs, g, t, rows)
