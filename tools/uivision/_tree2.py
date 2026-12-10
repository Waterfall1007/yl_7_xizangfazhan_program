# -*- coding: utf-8 -*-
"""Dump subtree of a named object: rect (parent-local abs), act, image sprite, text."""
import re, io, codecs, glob, os, sys

PREFAB = sys.argv[2] if len(sys.argv) > 2 else r'Assets\UIPerfabs\环境panel.prefab'
TAIL = sys.argv[1] if len(sys.argv) > 1 else '设备状态统计 (1)'

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    segs.append((m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]))


def hid(hdr):
    return int(re.search(r'&(\d+)', hdr).group(1))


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


go, act, rtb, img, tx, rtid = {}, {}, {}, {}, {}, {}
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
    if g and 'm_Sprite:' in body:
        img[g] = body
    if g and 'm_Text:' in body:
        tx[g] = body

father = {g: gid_of(field(b, 'm_Father')) for g, b in rtb.items()}
rt2go = {v: k for k, v in rtid.items()}
kids = {}
for g, f in father.items():
    pg = rt2go.get(f)
    kids.setdefault(pg, []).append(g)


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


guidmap = {}
for meta in glob.glob('Assets/UI/**/*.png.meta', recursive=True):
    t = io.open(meta, encoding='utf-8', errors='replace').read(400)
    m = re.search(r'guid: ([0-9a-f]{32})', t)
    if m:
        guidmap[m.group(1)] = os.path.basename(meta)[:-5]


def find_tail(tail):
    for g in rtb:
        out, cur, seen = [], g, set()
        while cur in go and cur not in seen:
            seen.add(cur)
            out.append(go[cur])
            cur = father.get(cur)
        if '/'.join(reversed(out)).endswith(tail):
            return g
    return None


root = find_tail(TAIL)
if not root:
    print('NOT FOUND', TAIL)
    sys.exit(1)

base = rect(root)
print('root =', TAIL, ' rect x[%.1f..%.1f] y[%.1f..%.1f]' % base)


def walk(g, depth):
    x0, x1, y0, y1 = rect(g)
    info = []
    if g in img:
        m = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})', img[g])
        info.append('img=' + (guidmap.get(m.group(1), '?') if m else 'none'))
        col = field(img[g], 'm_Color')
        if col and 'a: 1}' not in col:
            info.append('alpha=' + col)
    if g in tx:
        s = dec(field(tx[g], 'm_Text')) or ''
        info.append('text="%s"' % s.replace('\n', '\\n'))
        info.append('fs=%s' % field(tx[g], 'm_FontSize'))
        info.append('align=%s' % field(tx[g], 'm_Alignment'))
    print('%s%-22s act=%s x[%7.1f..%7.1f] w=%6.1f y[%7.1f..%7.1f] h=%6.1f  %s' %
          ('  ' * depth, (go.get(g) or '?')[:22], act.get(g), x0, x1, x1 - x0, y0, y1, y1 - y0,
           ' '.join(info)))
    for k in kids.get(g, []):
        walk(k, depth + 1)


walk(root, 0)
