# -*- coding: utf-8 -*-
"""Exact geometry of the two tab labels: rect + m_FontData alignment + expected
text centre in bar-local coordinates."""
import re, codecs

raw = open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read()
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}
ALIGN = {'0': 'UpperLeft', '1': 'UpperCenter', '2': 'UpperRight', '3': 'MiddleLeft',
         '4': 'MiddleCenter', '5': 'MiddleRight', '6': 'LowerLeft', '7': 'LowerCenter',
         '8': 'LowerRight'}


def dec(n):
    n = n.strip()
    if n.startswith('"') and n.endswith('"') and len(n) > 1:
        n = n[1:-1]
        try:
            n = codecs.decode(n, 'unicode_escape')
        except Exception:
            pass
    return n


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


def nm(gid):
    b = byid.get(gid)
    m = re.search(r'm_Name: (.*)', b[1]) if b else None
    return dec(m.group(1)) if m else '?'


def rect(tr):
    b = byid.get(tr)[1]
    g = lambda k: re.search(r'%s: \{x: ([-\d.]+), y: ([-\d.]+)\}' % k, b)
    s = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', b)
    om = re.search(r'm_OffsetMin: \{x: ([-\d.]+), y: ([-\d.]+)\}', b)
    oM = re.search(r'm_OffsetMax: \{x: ([-\d.]+), y: ([-\d.]+)\}', b)
    p = re.search(r'm_Pivot: \{x: ([-\d.]+), y: ([-\d.]+)\}', b)
    return dict(amin=g('m_AnchorMin'), amax=g('m_AnchorMax'), ap=g('m_AnchoredPosition'),
                sd=s, om=om, oM=oM, piv=p)


# buttons: 井巷工程 8474127706690539981 at x=108.3 w=217 ; 设备列表 7988863169169937682 at x=311.8 w=217
BTN = {'井巷工程': (108.3, 217.0, '8474127706690539981'), '设备列表': (311.8, 217.0, '7988863169169937682')}

print('bar-local expected text centre (Changebuttons origin at bar centre, bar 408 wide):')
for bname, (bx, bw, bg_) in BTN.items():
    for cls, bid, body in allb:
        if cls != '114' or 'm_FontData' not in body:
            continue
        t = re.search(r'\n  m_Text: (.*)', body)
        if not t or dec(t.group(1)) != bname:
            continue
        # owner GO of this Text component
        owner = None
        for ccls, cbid, cbody in allb:
            if ccls == '1' and ('component: {fileID: %s}' % bid) in cbody:
                owner = cbid
                break
        tr = go2tr[owner]
        r = rect(tr)
        al = re.search(r'm_Alignment: (\d)', body)
        fs = re.search(r'm_FontSize: ([-\d.]+)', body)
        amin = (float(r['amin'].group(1)), float(r['amin'].group(2)))
        amax = (float(r['amax'].group(1)), float(r['amax'].group(2)))
        ap = (float(r['ap'].group(1)), float(r['ap'].group(2)))
        sd = (float(r['sd'].group(1)), float(r['sd'].group(2)))
        w = bw * (amax[0] - amin[0]) + sd[0]
        cx = bx + ap[0] + w * (0.5 - (amin[0] + amax[0]) / 2)
        # centre of box relative to parent button centre
        box_cx = ap[0] + w * (0.5 - (amin[0] + amax[0]) / 2)
        print('  %-6s align=%-12s fs=%s  box w=%.1f  box centre offset=%.1f  -> bar-local %.1f' % (
            bname, ALIGN.get(al.group(1) if al else '?', '?'), fs.group(1) if fs else '?',
            w, box_cx, bx + box_cx))
