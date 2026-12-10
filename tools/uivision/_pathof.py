# -*- coding: utf-8 -*-
"""Print full path chain (name + rect) for objects whose name matches."""
import re, io, codecs, sys

PREFAB = sys.argv[1]
NEEDLE = sys.argv[2]

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [(m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]) for k, m in enumerate(ms)]


def hid(h):
    return int(re.search(r'&(\d+)', h).group(1))


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


def vec(s):
    m = re.search(r'x: ([-\d.e]+), y: ([-\d.e]+)', s or '')
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)


go, act, rtb, rtid = {}, {}, {}, {}
for hdr, body in segs:
    cls = int(re.search(r'!u!(\d+)', hdr).group(1))
    i = hid(hdr)
    g = gid_of(field(body, 'm_GameObject'))
    if cls == 1:
        go[i] = dec(field(body, 'm_Name'))
        act[i] = field(body, 'm_IsActive')
    elif cls == 224:
        rtb[g] = body
        rtid[g] = i

father = {g: gid_of(field(b, 'm_Father')) for g, b in rtb.items()}
rt2go = {v: k for k, v in rtid.items()}


def rect(g):
    b = rtb[g]
    amin, amax = vec(field(b, 'm_AnchorMin')), vec(field(b, 'm_AnchorMax'))
    piv, ap, sd = vec(field(b, 'm_Pivot')), vec(field(b, 'm_AnchoredPosition')), vec(field(b, 'm_SizeDelta'))
    par = father.get(g)
    if par in rtb:
        px0, px1, py0, py1 = rect(par)
    else:
        px0 = px1 = py0 = py1 = 0.0
    pw, ph = px1 - px0, py1 - py0
    ax = px0 + amin[0] * pw + (amax[0] - amin[0]) * pw * piv[0]
    ay = py0 + amin[1] * ph + (amax[1] - amin[1]) * ph * piv[1]
    cx, cy = ax + ap[0], ay + ap[1]
    w = (amax[0] - amin[0]) * pw + sd[0]
    h = (amax[1] - amin[1]) * ph + sd[1]
    return (cx - piv[0] * w, cx + (1 - piv[0]) * w, cy - piv[1] * h, cy + (1 - piv[1]) * h)


seen_names = set()
for g in rtb:
    nm = go.get(g) or ''
    if NEEDLE not in nm:
        continue
    x0, x1, y0, y1 = rect(g)
    if (x1 - x0) < 60:
        continue
    if nm in seen_names:
        continue
    seen_names.add(nm)
    chain, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        x0, x1, y0, y1 = rect(cur)
        chain.append('%s[act=%s w=%.1f h=%.1f x %.1f..%.1f y %.1f..%.1f]' %
                     (go[cur], act.get(cur), x1 - x0, y1 - y0, x0, x1, y0, y1))
        cur = rt2go.get(father.get(cur))
    print(' <- '.join(chain))
    print()
