# -*- coding: utf-8 -*-
"""Dump the tab-bar area of a panel prefab: node names, rects, Image sprites,
Text contents. Usage: python _dump_bar.py <prefab> [name-filter]"""
import re, io, codecs, sys, os

path = sys.argv[1]
filt = sys.argv[2] if len(sys.argv) > 2 else None
raw = io.open(path, encoding='utf-8', errors='replace').read()

docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
blocks = []
for i, (s, e) in enumerate(docs):
    end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
    m = re.match(r'--- !u!(\d+) &(\d+)', raw[s:e])
    blocks.append((m.group(1), m.group(2), raw[s:end]))
bmap = {b[1]: b for b in blocks}


def dec(n):
    n = n.strip()
    if len(n) > 1 and n[0] == '"' and n[-1] == '"':
        n = n[1:-1]
        try:
            n = codecs.decode(n, 'unicode_escape')
        except Exception:
            pass
    return n


tr2go, tr2fa, go2tr, gname, gact = {}, {}, {}, {}, {}
for cls, bid, body in blocks:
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
        gname[bid] = dec(n.group(1)) if n else '?'
        gact[bid] = a.group(1) if a else '?'

# sprite guid -> file name
sprites = {}
for root, dirs, files in os.walk('Assets'):
    for f in files:
        if f.endswith('.png.meta'):
            p = os.path.join(root, f)
            t = io.open(p, encoding='utf-8', errors='replace').read()
            m = re.search(r'guid: ([0-9a-f]+)', t)
            if m:
                sprites[m.group(1)] = f[:-5]


def comps(go):
    seg = bmap[go][2]
    out = []
    for m in re.finditer(r'component: \{fileID: (\d+)\}', seg):
        c = bmap.get(m.group(1))
        if c:
            out.append((c[0], c[1], c[2]))
    return out


def rect_of(go):
    tr = go2tr.get(go)
    if not tr:
        return ''
    seg = bmap[tr][2]

    def gv(k):
        m = re.search(r'%s: \{x: ([-\d.]+), y: ([-\d.]+)\}' % k, seg)
        return '%s,%s' % (m.group(1), m.group(2)) if m else '?'
    return 'ap(%s) sd(%s) a(%s)-(%s) piv(%s)' % (
        gv('m_AnchoredPosition'), gv('m_SizeDelta'), gv('m_AnchorMin'),
        gv('m_AnchorMax'), gv('m_Pivot'))


def img_of(go):
    for cls, bid, body in comps(go):
        if cls == '114' and 'm_Sprite' in body:
            sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', body)
            a = re.search(r'm_Color: \{r: ([-\d.]+), g: ([-\d.]+), b: ([-\d.]+), a: ([-\d.]+)\}', body)
            ty = re.search(r'm_Type: (\d)', body)
            pa = re.search(r'm_PreserveAspect: (\d)', body)
            return 'sprite=%s color=(%s) a=%s type=%s preserve=%s' % (
                sprites.get(sp.group(2), sp.group(2)[:8]) if sp else None,
                a.groups()[:3] if a else None,
                a.group(4) if a else None,
                ty.group(1) if ty else '?',
                pa.group(1) if pa else '?')
    return ''


def text_of(go):
    for cls, bid, body in comps(go):
        if cls == '114' and 'm_FontData' in body:
            t = re.search(r'\n  m_Text: (.*)', body)
            al = re.search(r'm_Alignment: (\d)', body)
            fs = re.search(r'm_FontSize: ([-\d.]+)', body)
            c = re.search(r'm_Color: \{r: ([-\d.]+), g: ([-\d.]+), b: ([-\d.]+), a: ([-\d.]+)\}', body)
            b = re.search(r'm_BestFit: (\d)', body)
            return 'text=%r align=%s fs=%s color=(%s) a=%s bestfit=%s' % (
                dec(t.group(1)) if t else '', al.group(1) if al else '?',
                fs.group(1) if fs else '?', c.groups()[:3] if c else None,
                c.group(4) if c else None, b.group(1) if b else '?')
    return ''


def walk(go, depth=0):
    if depth > 4:
        return
    kids = [tr2go[b[1]] for b in blocks if b[0] in ('4', '224')
            and ('m_Father: {fileID: %s}' % go2tr[go]) in b[2]]
    for k in kids:
        if not k:
            continue
        print('  ' * depth + '%-28s act=%s %s' % (gname.get(k, '?'), gact.get(k, '?'), rect_of(k)))
        extra = ' '.join(x for x in (img_of(k), text_of(k)) if x)
        if extra:
            print('  ' * depth + '    ' + extra)
        walk(k, depth + 1)


roots = [gid for gid, n in gname.items()
         if filt is None or filt in n]
if filt:
    for r in roots[:6]:
        print('=== %s (%s) act=%s %s' % (gname[r], r, gact.get(r), rect_of(r)))
        walk(r)
        print()
