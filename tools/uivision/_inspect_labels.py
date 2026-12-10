# -*- coding: utf-8 -*-
"""Print elements: chains + rects for tab labels/buttons; check text positions."""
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


tr2go, tr2fa, go2tr, rect = {}, {}, {}, {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid
        if f:
            tr2fa[bid] = f.group(1)
    if cls == '224':
        ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        if ap and sd:
            rect[bid] = (float(ap.group(1)), float(ap.group(2)), float(sd.group(1)), float(sd.group(2)))

acts = {bid: re.search(r'm_IsActive: (\d)', b[1]).group(1) for bid, b in byid.items() if b[0] == '1'}


def chain(go):
    out, tr = [], go2tr.get(go)
    while tr:
        g = tr2go.get(tr)
        r = rect.get(tr)
        out.append('%s%s(act=%s)' % (goname(g), ('[%.1f,%.1f %.0fx%.0f]' % r) if r else '', acts.get(g, '?')))
        tr = tr2fa.get(tr)
    return ' < '.join(out)


print('--- labels & buttons in Changebuttons subtree ---')
for cls, bid, body in allb:
    if cls == '1':
        n = goname(bid)
        if n in ('Changebuttons (1)', '井巷工程', '设备列表') or n.startswith('Text (Legacy)'):
            ch = chain(bid)
            if 'Changebuttons' in ch:
                print(ch)
