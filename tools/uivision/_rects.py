# -*- coding: utf-8 -*-
"""Compute absolute rects honouring anchors, for the tab row + labels."""
import re, io, codecs
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i + 1])] = (int(blocks[i]), blocks[i + 2])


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


go, rt = {}, {}
for fid, (cls, b) in docs.items():
    if cls == 1:
        go[fid] = dec(field(b, 'm_Name'))
    elif cls == 224:
        g = gid_of(field(b, 'm_GameObject'))
        if g:
            rt[g] = b

father = {}
for g, b in rt.items():
    father[g] = gid_of(field(b, 'm_Father'))


def rect(g):
    """returns (xmin, xmax, ymin, ymax) in parent-local space; root fallback"""
    b = rt[g]
    amin, amax = vec(field(b, 'm_AnchorMin')), vec(field(b, 'm_AnchorMax'))
    piv = vec(field(b, 'm_Pivot'))
    ap, sd = vec(field(b, 'm_AnchoredPosition')), vec(field(b, 'm_SizeDelta'))
    par = father.get(g)
    if par in rt:
        px0, px1, py0, py1 = rect(par)
    else:
        px0, px1, py0, py1 = 0.0, 0.0, 0.0, 0.0
    pw, ph = px1 - px0, py1 - py0
    ax = px0 + amin[0] * pw + (amax[0] - amin[0]) * pw * piv[0]
    ay = py0 + amin[1] * ph + (amax[1] - amin[1]) * ph * piv[1]
    cx, cy = ax + ap[0], ay + ap[1]
    w = (amax[0] - amin[0]) * pw + sd[0]
    h = (amax[1] - amin[1]) * ph + sd[1]
    return (cx - piv[0] * w, cx + (1 - piv[0]) * w, cy - piv[1] * h, cy + (1 - piv[1]) * h)


def find(name, parent=None):
    for g, nm in go.items():
        if nm == name and g in rt:
            if parent is None or (father.get(g) in go and go[father.get(g)] == parent):
                yield g


def path(g):
    out, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        out.append(go[cur])
        cur = father.get(cur)
    return '/'.join(reversed(out))


KEEP = ('Changebuttons (1)', 'tab条_井巷', 'tab条_设备', 'Text (Legacy)', '井巷工程', '设备列表')
for g in list(rt.keys()):
    pt = path(g)
    if not any(k in pt for k in KEEP):
        continue
    if pt.count('/') > 4:
        continue
    x0, x1, y0, y1 = rect(g)
    print('%-58s x[%8.2f .. %8.2f] w=%7.2f  y[%8.2f .. %8.2f]' %
          (pt[-58:], x0, x1, x1 - x0, y0, y1))
