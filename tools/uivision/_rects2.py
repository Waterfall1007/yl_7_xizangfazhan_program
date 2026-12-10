# -*- coding: utf-8 -*-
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
father = {g: gid_of(field(b, 'm_Father')) for g, b in rt.items()}


def info(g):
    b = rt[g]
    return dict(amin=vec(field(b, 'm_AnchorMin')), amax=vec(field(b, 'm_AnchorMax')),
                piv=vec(field(b, 'm_Pivot')), ap=vec(field(b, 'm_AnchoredPosition')),
                sd=vec(field(b, 'm_SizeDelta')))


def rect(g):
    d = info(g)
    par = father.get(g)
    if par in rt:
        px0, px1, py0, py1 = rect(par)
    else:
        px0 = px1 = py0 = py1 = 0.0
    pw, ph = px1 - px0, py1 - py0
    ax = px0 + d['amin'][0] * pw + (d['amax'][0] - d['amin'][0]) * pw * d['piv'][0]
    ay = py0 + d['amin'][1] * ph + (d['amax'][1] - d['amin'][1]) * ph * d['piv'][1]
    cx, cy = ax + d['ap'][0], ay + d['ap'][1]
    w = (d['amax'][0] - d['amin'][0]) * pw + d['sd'][0]
    h = (d['amax'][1] - d['amin'][1]) * ph + d['sd'][1]
    return (cx - d['piv'][0] * w, cx + (1 - d['piv'][0]) * w,
            cy - d['piv'][1] * h, cy + (1 - d['piv'][1]) * h)


def show(g, label):
    x0, x1, y0, y1 = rect(g)
    d = info(g)
    print('%-26s x[%8.2f..%8.2f] w=%7.2f y[%8.2f..%8.2f] a=%s/%s piv=%s sd=%s ap=%s' %
          (label, x0, x1, x1 - x0, y0, y1, d['amin'], d['amax'], d['piv'], d['sd'], d['ap']))


def child(name, parent):
    for g, nm in go.items():
        if nm == name and g in rt and father.get(g) in go and go[father[g]] == parent:
            yield g


def find_name_under(path_tail):
    for g in rt:
        out, cur, seen = [], g, set()
        while cur in go and cur not in seen:
            seen.add(cur)
            out.append(go[cur])
            cur = father.get(cur)
        pt = '/'.join(reversed(out))
        if pt.endswith(path_tail):
            return g
    return None


for tail in ['Changebuttons (1)',
             'Changebuttons (1)/井巷工程',
             'Changebuttons (1)/井巷工程/Text (Legacy)',
             'Changebuttons (1)/设备列表',
             'Changebuttons (1)/设备列表/Text (Legacy)',
             '井巷List (1)/tab条_井巷',
             '设备列表/tab条_设备']:
    g = find_name_under(tail)
    if g:
        show(g, tail)
    else:
        print('MISS', tail)
