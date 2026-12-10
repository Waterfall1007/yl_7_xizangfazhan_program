# -*- coding: utf-8 -*-
"""Ground truth: which Images actually paint the env-panel tab bar, and how the
two labels are laid out (alignment + absolute rect)."""
import re, codecs

raw = open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read()
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}

GUIDS = {
    '99789c8605e7382e8a9cc75c5d53e26c': '井巷工程.png[左亮]',
    '536863db914b7db1e041b43386e7bb4c': '设备列表.png[右亮]',
    '80a842c96ec220645b6e014f53812a9c': '按钮选中.png',
    '99640f7baf61d824780e4e27c7aa2334': '按钮默认.png',
}
TEXT_ALIGN = {'0': 'UpperLeft', '1': 'UpperCenter', '2': 'UpperRight', '3': 'MiddleLeft',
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


# ---- build tree ------------------------------------------------------------
tr2go, tr2fa, go2tr, rect, scale = {}, {}, {}, {}, {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid
        if f:
            tr2fa[bid] = f.group(1)
    if cls == '224':
        ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        sc = re.search(r'm_LocalScale: \{x: ([-\d.]+), y: ([-\d.]+), z: ([-\d.]+)\}', body)
        am = re.search(r'm_AnchorMin: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        aM = re.search(r'm_AnchorMax: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        pv = re.search(r'm_Pivot: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
        if ap and sd:
            rect[bid] = dict(x=float(ap.group(1)), y=float(ap.group(2)),
                             w=float(sd.group(1)), h=float(sd.group(2)),
                             amin=(float(am.group(1)), float(am.group(2))) if am else (0.5, 0.5),
                             amax=(float(aM.group(1)), float(aM.group(2))) if aM else (0.5, 0.5),
                             piv=(float(pv.group(1)), float(pv.group(2))) if pv else (0.5, 0.5))
        if sc:
            scale[bid] = (float(sc.group(1)), float(sc.group(2)))

acts = {bid: re.search(r'm_IsActive: (\d)', b[1]).group(1) for bid, b in byid.items() if b[0] == '1'}


def name_of(gid):
    b = byid.get(gid)
    if not b:
        return '?'
    m = re.search(r'm_Name: (.*)', b[1])
    return dec(m.group(1)) if m else '?'


def parent_rect_sum(tr):
    """Sum of anchoredPosition of ancestors (no stretch/scale handling beyond local)."""
    x = y = 0.0
    sx = sy = 1.0
    cur = tr
    while cur:
        r = rect.get(cur)
        if r:
            x += r['x'] * sx
            y += r['y'] * sy
            s = scale.get(cur, (1.0, 1.0))
            sx *= s[0]
            sy *= s[1]
        cur = tr2fa.get(cur)
    return x, y


def active_chain(go):
    tr = go2tr.get(go)
    while tr:
        g = tr2go.get(tr)
        if acts.get(g, '1') == '0':
            return False
        tr = tr2fa.get(tr)
    return True


def abs_center(gid):
    tr = go2tr.get(gid)
    r = rect.get(tr)
    if not r:
        return None
    px, py = parent_rect_sum(tr2fa.get(tr))
    return px + r['x'], py + r['y'], r


print('=== 1) every Image whose rect sits in the tab-bar band (bg-local y 440..520) ===')
for cls, bid, body in allb:
    if cls != '114':
        continue
    sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', body)
    col = re.search(r'm_Color: \{r: [\d.]+, g: [\d.]+, b: [\d.]+, a: ([\d.]+)\}', body)
    if not sp:
        continue
    # find owning GO
    owner = None
    for t, g in tr2go.items():
        pass
    for ccls, cbid, cbody in allb:
        if ccls == '1' and ('component: {fileID: %s}' % bid) in cbody:
            owner = cbid
            break
    if owner is None:
        continue
    ac = abs_center(owner)
    if not ac:
        continue
    cx, cy, r = ac
    if not (-560 <= cx <= -100 and 430 <= cy <= 540):
        continue
    print('  %-14s sprite=%-24s alpha=%s  local=(%.1f,%.1f) size=%.0fx%.0f  activeInHier=%s' % (
        name_of(owner), GUIDS.get(sp.group(2), sp.group(2)), col.group(1) if col else '?',
        cx, cy, r['w'], r['h'], active_chain(owner)))

print('\n=== 2) the two tab labels ===')
for cls, bid, body in allb:
    if cls != '114':
        continue
    m = re.search(r'm_Text: (.*)', body)
    al = re.search(r'm_Alignment: (\d)', body)
    if not al:
        continue
    owner = None
    for ccls, cbid, cbody in allb:
        if ccls == '1' and ('component: {fileID: %s}' % bid) in cbody:
            owner = cbid
            break
    if owner is None:
        continue
    nm = name_of(owner)
    ac = abs_center(owner)
    if not ac:
        continue
    cx, cy, r = ac
    if not (100 < cx < 400 and 400 < cy < 560):
        continue
    txt = dec(m.group(1)) if m else ''
    tr = go2tr.get(owner)
    am, aM = r['amin'], r['amax']
    print('  %-18s parent=%-12s local=(%.1f,%.1f) size=%.0fx%.0f anchors=%s..%s align=%s  text=%r' % (
        nm, name_of(tr2go.get(tr2fa.get(tr), '')), cx, cy, r['w'], r['h'], am, aM,
        TEXT_ALIGN.get(al.group(1), al.group(1)), txt[:14]))
    # text center given alignment
    if am != aM:
        print('      -> STRETCH rect; visible text hugs %s' % TEXT_ALIGN.get(al.group(1), '?'))
    else:
        print('      -> text box center x = %.1f' % cx)
