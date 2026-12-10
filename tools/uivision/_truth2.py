# -*- coding: utf-8 -*-
"""Direct dump: the two tab buttons + the two per-module 408 bars."""
import re, codecs

raw = open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read()
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}
G = {'99789c8605e7382e8a9cc75c5d53e26c': '井巷工程.png[左亮]',
     '536863db914b7db1e041b43386e7bb4c': '设备列表.png[右亮]',
     '80a842c96ec220645b6e014f53812a9c': '按钮选中.png',
     '99640f7baf61d824780e4e27c7aa2334': '按钮默认.png'}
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

acts = {bid: re.search(r'm_IsActive: (\d)', b[1]).group(1) for bid, b in byid.items() if b[0] == '1'}


def nm(gid):
    b = byid.get(gid)
    if not b:
        return '?'
    m = re.search(r'm_Name: (.*)', b[1])
    return dec(m.group(1)) if m else '?'


def kids_of(gid):
    tr = go2tr.get(gid)
    out = []
    for cls, bid, body in allb:
        if cls in ('4', '224'):
            f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
            if f and f.group(1) == tr:
                out.append(tr2go[bid])
    return out


def chain_pos(gid):
    out = []
    tr = go2tr.get(gid)
    while tr:
        r = rect_of_tr(tr)
        g = tr2go.get(tr)
        out.append('%s(%.1f,%.1f %.0fx%.0f,act=%s)' % (nm(g), r[0], r[1], r[2], r[3], acts.get(g, '?')))
        tr = tr2fa.get(tr)
    return ' < '.join(out)


def rect_of_tr(tr):
    b = byid.get(tr)
    if not b:
        return (0, 0, 0, 0)
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', b[1])
    if not ap or not sd:
        return (0, 0, 0, 0)
    return (float(ap.group(1)), float(ap.group(2)), float(sd.group(1)), float(sd.group(2)))


def dump(gid, ind=0):
    print(' ' * ind + '[' + nm(gid) + '] act=' + acts.get(gid, '?') + '  ' + chain_pos(gid).split(' < ')[0])
    for m in re.finditer(r'component: \{fileID: (\d+)\}', byid[gid][1]):
        cid = m.group(1)
        cb = byid.get(cid)
        if not cb:
            continue
        body = cb[1]
        if cb[0] == '114':
            sp = re.search(r'm_Sprite: \{fileID: (-?\d+)(?:, guid: ([0-9a-f]+))?', body)
            a = re.search(r'm_Color: \{r: [\d.]+, g: [\d.]+, b: [\d.]+, a: ([\d.]+)\}', body)
            t = re.search(r'\n  m_Text: (.*)', body)
            al = re.search(r'\n  m_Alignment: (\d)', body)
            fs = re.search(r'\n  m_FontSize: ([-\d.]+)', body)
            line = ' ' * (ind + 3) + 'Image/Text'
            if sp:
                line += ' sprite=' + (G.get(sp.group(2), sp.group(2) or 'None'))
            if a:
                line += ' alpha=' + a.group(1)
            if al:
                line += ' align=' + ALIGN.get(al.group(1), al.group(1))
            if fs:
                line += ' fs=' + fs.group(1)
            if t:
                line += ' text=' + repr(dec(t.group(1))[:16])
            print(line)
        if 'isSelectedState' in body:
            st = re.search(r'\n  isSelectedState: (\d)', body)
            print(' ' * (ind + 3) + 'ButtonManager_New isSelectedState=' + (st.group(1) if st else '?'))
    for k in kids_of(gid):
        dump(k, ind + 2)


for want in ('Changebuttons (1)', '井巷List (1)'):
    for cls, bid, body in allb:
        if cls == '1' and nm(bid) == want:
            print('########', want, bid)
            dump(bid)
            break

# the 设备列表 module subtree, limited to its tab bar
for cls, bid, body in allb:
    if cls == '1' and nm(bid) == '设备列表' and bid == '6176006452920173093':
        print('######## 设备列表 module', bid, 'act=', acts.get(bid))
        for k in kids_of(bid):
            if 'tab条' in nm(k):
                dump(k, 2)
        break
