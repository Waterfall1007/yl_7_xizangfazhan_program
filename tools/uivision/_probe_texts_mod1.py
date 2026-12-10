# -*- coding: utf-8 -*-
"""List every text draw for module 1 with its owner and position."""
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')]


def dec(s):
    if s is None:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape') if '\\u' in s else s


rt_owner, rt_ap, rt_size, rt_kids, rt_father = {}, {}, {}, {}, {}
go_act, go_comps, go_name = {}, {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_act[sid] = field(b, 'm_IsActive') == '1'
        go_comps[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]
        go_name[sid] = dec(field(b, 'm_Name'))
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_ap[sid] = vec(field(b, 'm_AnchoredPosition'))[:2]
        rt_size[sid] = vec(field(b, 'm_SizeDelta'))[:2]
        rt_father[sid] = gid(field(b, 'm_Father'))
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        rt_kids[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]

MOD = 1247260492479163340


def walk(rt, d, ox, oy):
    for ch in rt_kids.get(rt, []):
        go = rt_owner.get(ch)
        ax, ay = rt_ap[ch]
        cx, cy = ox + ax, oy + ay
        act = go_act.get(go, True)
        for c in go_comps.get(go, []):
            cls, b = segs[c]
            if cls == 114 and 'm_Text:' in b:
                t = dec(field(b, 'm_Text'))
                fs = re.search(r'm_FontSize: (\d+)', b)
                al = re.search(r'm_Alignment: (\d+)', b)
                if t.strip():
                    print('%-16s %s text=%r fs=%s al=%s pos=(%.1f,%.1f) size=%s comp=%d'
                          % (go_name.get(go), 'ON ' if act else 'off', t,
                             fs.group(1) if fs else '?', al.group(1) if al else '?',
                             cx, cy, rt_size[ch], c))
        walk(ch, d + 1, cx, cy)


walk(MOD, 0, 0, 0)
