# -*- coding: utf-8 -*-
"""Locate tab条_井巷 / tab条_设备 and print full ancestor chain with rects."""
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


def nm(gid):
    b = byid.get(gid)
    if not b:
        return '?'
    m = re.search(r'm_Name: (.*)', b[1])
    return dec(m.group(1)) if m else '?'


tr2go, tr2fa, go2tr = {}, {}, {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid
        if f:
            tr2fa[bid] = f.group(1)


def rt(tr):
    b = byid.get(tr)
    if not b:
        return None
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    am = re.search(r'm_AnchorMin: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    aM = re.search(r'm_AnchorMax: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    if not (ap and sd):
        return None
    return (float(ap.group(1)), float(ap.group(2)), float(sd.group(1)), float(sd.group(2)),
            (am.group(1), am.group(2)) if am else None, (aM.group(1), aM.group(2)) if aM else None)


for cls, bid, body in allb:
    if cls != '1':
        continue
    n = nm(bid)
    if n not in ('tab条_井巷', 'tab条_设备'):
        continue
    print('####', n, bid)
    tr = go2tr.get(bid)
    depth = 0
    while tr:
        g = tr2go.get(tr)
        r = rt(tr)
        print('  %s%-18s pos=%s size=%s anchors=%s..%s' % (
            '  ' * depth, nm(g),
            (r[0], r[1]) if r else '?', (r[2], r[3]) if r else '?',
            r[4] if r else '?', r[5] if r else '?'))
        tr = tr2fa.get(tr)
        depth += 1
