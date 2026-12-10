# -*- coding: utf-8 -*-
"""Inspect the two Changebuttons tab buttons: Image, ButtonManager_New, Text children."""
import re, codecs

raw = open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read()
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}


def dec(n):
    n = n.strip()
    if n.startswith('"') and n.endswith('"') and len(n) > 1:
        n = n[1:-1]
        try:
            n = codecs.decode(n, 'unicode_escape')
        except Exception:
            pass
    return n


def goname(gid):
    b = byid.get(gid)
    return dec(re.search(r'm_Name: (.*)', b[1]).group(1)) if b else '?'


# map transform->go to know owners
tr2go = {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)

# find the two button GOs under Changebuttons (1): names 井巷工程 / 设备列表 with 217x47
buttons = []
for cls, bid, body in allb:
    if cls == '1':
        n = goname(bid)
        if n in ('井巷工程', '设备列表'):
            tr = re.search(r'component: \{fileID: (\d+)\}', body).group(1)
            if tr in [b for b in tr2go] and '217' in raw[raw.find(tr):raw.find(tr) + 3000]:
                pass
            buttons.append((n, bid))

# simpler: walk Changebuttons children
cb = None
for cls, bid, body in allb:
    if cls == '1' and goname(bid) == 'Changebuttons (1)':
        cb = bid
        break
cbtr = re.search(r'component: \{fileID: (\d+)\}', byid[cb][1]).group(1)
children = []
for cls, bid, body in allb:
    if cls in ('4', '224'):
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if f and f.group(1) == cbtr:
            children.append(tr2go[bid])

for g in children:
    print('=== GO', goname(g), g)
    for m in re.finditer(r'component: \{fileID: (\d+)\}', byid[g][1]):
        cid = m.group(1)
        cb2 = byid.get(cid)
        if not cb2:
            continue
        body = cb2[1]
        if cb2[0] == '114':
            print('  Image', cid)
            for k in ('m_Sprite', 'm_Color', 'm_Type', 'm_PreserveAspect', 'm_RaycastTarget'):
                mm = re.search(r'\n  %s: (.*)' % k, body)
                if mm:
                    print('    ', k, '=', mm.group(1)[:80])
        if cb2[0] == '114' and False:
            pass
        if 'onSelectUI' in body or 'isSelectedState' in body:
            print('  ButtonManager_New', cid)
            for k in ('onSelectUI', 'onDeselectUI', 'SelectObj', 'DesSelectObj',
                      'isSelectedState', 'isDefaultExcludeOtherButtons'):
                mm = re.search(r'\n  %s: (.*)' % k, body)
                if mm:
                    print('    ', k, '=', mm.group(1)[:90])
