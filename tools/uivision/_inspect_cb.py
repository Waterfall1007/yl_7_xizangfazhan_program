# -*- coding: utf-8 -*-
"""Dump the Changebuttons tab-bar subtree with sprites and activation."""
import re, codecs

raw = open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read()
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}

G = {'99789c8605e7382e8a9cc75c5d53e26c': '井巷工程.png(左亮)',
     '536863db914b7db1e041b43386e7bb4c': '设备列表.png(右亮)'}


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


kids = {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if f and g:
            kids.setdefault(f.group(1), []).append(g.group(1))


def first_tr(gid):
    for m in re.finditer(r'component: \{fileID: (\d+)\}', byid[gid][1]):
        cb = byid.get(m.group(1))
        if cb and cb[0] in ('4', '224'):
            return m.group(1)
    return None


def info(gid):
    b = byid[gid][1]
    act = re.search(r'm_IsActive: (\d)', b).group(1)
    parts = []
    for m in re.finditer(r'component: \{fileID: (\d+)\}', b):
        cb = byid.get(m.group(1))
        if not cb:
            continue
        if cb[0] == '114':
            sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', cb[1])
            a = re.search(r'm_Color: \{r: [\d.]+, g: [\d.]+, b: [\d.]+, a: ([\d.]+)\}', cb[1])
            parts.append('sprite=%s a=%s' % (G.get(sp.group(2), sp.group(2)) if sp else None,
                                             a.group(1) if a else '?'))
        if cb[0] == '222':
            ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', cb[1])
            sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', cb[1])
            if ap and sd:
                parts.append('pos=(%s,%s) size=%sx%s' % (ap.group(1), ap.group(2),
                                                         sd.group(1), sd.group(2)))
    return act, ' '.join(parts)


def dump(gid, ind=0):
    act, extra = info(gid)
    print(' ' * ind + '%-18s act=%s %s' % (goname(gid), act, extra))
    for g in kids.get(first_tr(gid), []):
        dump(g, ind + 2)


for bid, b in byid.items():
    if b[0] == '1' and dec(re.search(r'm_Name: (.*)', b[1]).group(1)) == 'Changebuttons (1)':
        dump(bid)
        break
