# -*- coding: utf-8 -*-
"""Dump subtree by RectTransform id (or GO id)."""
import io
import re
import sys

P = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])

SPR = {}
for root, dd, fs in __import__('os').walk('Assets'):
    for f in fs:
        if f.endswith('.png.meta'):
            try:
                g = re.search(r'guid: (\w+)', io.open(__import__('os').path.join(root, f), encoding='utf-8').read()).group(1)
                SPR[g] = f[:-5]
            except Exception:
                pass


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if not s:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode().decode('unicode_escape') if '\\u' in s else s


def vec(b, n, d=0.0):
    m = re.search(r'\n  ' + n + r': \{x: ([-\d.e]+), y: ([-\d.e]+)\}', b)
    return (float(m.group(1)), float(m.group(2))) if m else (d, d)


go_name, go_act, go_comp = {}, {}, {}
rt_owner, rt_children = {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_act[sid] = field(b, 'm_IsActive')
        go_comp[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]


def rtinfo(rt):
    b = segs[rt][1]
    ap = vec(b, 'm_AnchoredPosition')
    sd = vec(b, 'm_SizeDelta')
    return ap, sd


def info(rt):
    go = rt_owner.get(rt)
    b = segs[rt][1]
    ap, sd = rtinfo(rt)
    img, col, alpha = None, None, None
    txt = fs = al = None
    for c in go_comp.get(go, []):
        cls, cb = segs.get(c, (0, ''))
        if cls == 114:
            if 'm_Sprite' in cb:
                img = SPR.get(re.search(r'guid: (\w+)', field(cb, 'm_Sprite') or '').group(1)) if 'guid' in (field(cb, 'm_Sprite') or '') else None
                col = field(cb, 'm_Color')
                alpha = field(cb, 'm_Alpha')
            if 'm_FontData' in cb:
                fd = cb[cb.index('m_FontData'):]
                txt = dec(field(fd, 'm_Text'))
                fs = field(fd, 'm_FontSize')
                al = field(fd, 'm_Alignment')
    s = '%-22s rt=%d act=%s ap=(%7.2f,%7.2f) size=(%6.1f,%6.1f)' % (
        go_name.get(go, '?')[:22], rt, go_act.get(go), ap[0], ap[1], sd[0], sd[1])
    if img:
        s += ' img=%s' % img
    if col:
        s += ' color=%s' % col
    if txt is not None:
        s += ' text=%r fs=%s al=%s' % (txt, fs, al)
    return s


def dump(rt, depth=0):
    print('  ' * depth + info(rt))
    for c in rt_children.get(rt, []):
        dump(c, depth + 1)


dump(int(sys.argv[1]))
