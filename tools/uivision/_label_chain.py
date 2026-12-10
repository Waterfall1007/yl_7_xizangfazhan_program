# -*- coding: utf-8 -*-
"""For each Text node whose content is 设备列表 / 井巷工程, print the ancestor chain
with activation flags and the accumulated anchoredPosition (approximate absolute x),
so we can tell which label lands at runtime design x≈381."""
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


tr2go, tr2fa, go2tr, go2name, go2act = {}, {}, {}, {}, {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid
        if f:
            tr2fa[bid] = f.group(1)
    elif cls == '1':
        n = re.search(r'm_Name: (.*)', body)
        a = re.search(r'm_IsActive: (\d)', body)
        go2name[bid] = dec(n.group(1)) if n else '?'
        go2act[bid] = a.group(1) if a else '?'


def ap(tr):
    b = byid.get(tr)
    if not b:
        return None
    m = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    return (float(m.group(1)), float(m.group(2))) if m else None


# text component -> owner GO
owner_of = {}
for cls, bid, body in allb:
    if cls == '114' and 'm_FontData' in body:
        t = re.search(r'\n  m_Text: (.*)', body)
        for ccls, cbid, cbody in allb:
            if ccls == '1' and ('component: {fileID: %s}' % bid) in cbody:
                owner_of[cbid] = dec(t.group(1)) if t else ''
                break

for gid, txt in owner_of.items():
    if txt not in (u'\u8bbe\u5907\u5217\u8868', u'\u4e95\u5df7\u5de5\u7a0b'):
        continue
    tr = go2tr.get(gid)
    chain = []
    cur = tr
    x = 0.0
    while cur and cur != '0':
        go = tr2go.get(cur)
        a = ap(cur)
        if a:
            x += a[0]
        chain.append('%s(act=%s,%+.1f)' % (go2name.get(go, '?'), go2act.get(go, '?'), a[0] if a else 0.0))
        cur = tr2fa.get(cur)
    print(u'%s  abs_x=%.1f' % (txt, x))
    print('   ' + ' <- '.join(chain))
