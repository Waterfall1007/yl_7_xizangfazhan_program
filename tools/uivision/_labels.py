# -*- coding: utf-8 -*-
"""Report every Text whose string is 设备列表 / 井巷工程 with path + RT rect."""
import re, io, codecs
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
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


go, rt, txts = {}, {}, {}
for hdr, body in segs:
    cls = int(re.search(r'!u!(\d+)', hdr).group(1))
    i = hid(hdr)
    if cls == 1:
        go[i] = dec(field(body, 'm_Name'))
    elif cls == 224:
        rt[i] = (gid_of(field(body, 'm_GameObject')), body)
    elif 'm_Text:' in body:
        txts[i] = (gid_of(field(body, 'm_GameObject')), body)

father = {g: gid_of(field(b, 'm_Father')) for (g, b) in rt.values() if g}


def path(g):
    out, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        out.append(go[cur])
        cur = father.get(cur)
    return '/'.join(reversed(out))


for i, (g, body) in txts.items():
    t = dec(field(body, 'm_Text')) or ''
    if t not in ('设备列表', '井巷工程'):
        continue
    rtb = None
    for g2, b2 in rt.values():
        if g2 == g:
            rtb = b2
    print('--- Text "%s"  go=%s' % (t, g))
    print('    path:', path(g))
    if rtb:
        print('    RT ap=%s sd=%s align=%s' % (field(rtb, 'm_AnchoredPosition'),
                                              field(rtb, 'm_SizeDelta'),
                                              field(body, 'm_Alignment')))
    print('    fs=%s color=%s' % (field(body, 'm_FontSize'), field(body, 'm_Color')))
