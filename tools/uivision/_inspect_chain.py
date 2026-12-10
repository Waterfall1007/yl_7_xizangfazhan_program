# -*- coding: utf-8 -*-
"""Print parent chain (+ activation) for chosen nodes."""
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


# transform -> (gameobject, father)
tr2go, tr2fa = {}, {}
go2tr = {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
        if f:
            tr2fa[bid] = f.group(1)
        if g:
            go2tr.setdefault(g.group(1), bid)

acts = {}
for cls, bid, body in allb:
    if cls == '1':
        acts[bid] = re.search(r'm_IsActive: (\d)', body).group(1)


def chain(go):
    out = []
    tr = go2tr.get(go)
    while tr:
        g = tr2go.get(tr)
        out.append('%s(act=%s)' % (goname(g), acts.get(g, '?')))
        tr = tr2fa.get(tr)
    return ' < '.join(out)


for cls, bid, body in allb:
    if cls == '1':
        n = dec(re.search(r'm_Name: (.*)', body).group(1))
        if n in ('tab条_设备', 'tab条_井巷', 'Changebuttons (1)', 'DeviceList'):
            print('%-14s %s' % (n, chain(bid)))
