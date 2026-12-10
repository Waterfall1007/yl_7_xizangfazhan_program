# -*- coding: utf-8 -*-
"""Lay out the 实时状态统计 module: header bar + 3 cards (row 1) + 4 cards (row 2).

Reparents the 7 stat cards from `Image (1)` to the module root, normalises
anchors to centre, and rewrites the inner texts so every card reads
label / value / unit.
"""
import re, io, codecs, os, shutil, sys

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_stats_layout'
MODULE = '设备状态统计 (1)'

os.makedirs(os.path.dirname(BACKUP), exist_ok=True)
if not os.path.exists(BACKUP):
    shutil.copy2(PREFAB, BACKUP)

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    start = m.end()
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs.append({'hdr': m.group(0), 'start': start, 'end': end, 'body': txt[start:end],
                 'cls': int(m.group(1)), 'id': int(m.group(2))})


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


go_name, go_act, go_seg, rt_seg, byrt, rt_of_go = {}, {}, {}, {}, {}, {}
for s in segs:
    g = gid_of(field(s['body'], 'm_GameObject'))
    if s['cls'] == 1:
        go_name[s['id']] = dec(field(s['body'], 'm_Name'))
        go_act[s['id']] = field(s['body'], 'm_IsActive')
        go_seg[s['id']] = s
    elif s['cls'] == 224:
        rt_seg[g] = s
        byrt[s['id']] = g
        rt_of_go[g] = s['id']


def children(rt_id):
    g = byrt.get(rt_id)
    b = rt_seg[g]['body'] if g in rt_seg else ''
    m = re.search(r'm_Children:\n((?:  - \{fileID: -?\d+\}\n)+)', b)
    return [int(x) for x in re.findall(r'fileID: (-?\d+)', m.group(1))] if m else []


def set_children(rt_id, ids):
    g = byrt[rt_id]
    s = rt_seg[g]
    if ids:
        block = 'm_Children:\n' + ''.join('  - {fileID: %d}\n' % i for i in ids)
    else:
        block = 'm_Children: []\n'
    if re.search(r'm_Children:\n(?:  - \{fileID: -?\d+\}\n)*', s['body']):
        s['body'] = re.sub(r'm_Children:\n(?:  - \{fileID: -?\d+\}\n)*', block, s['body'], count=1)
    else:
        s['body'] = s['body'].replace('m_Children: []\n', block, 1)


def setf(body, name, value):
    pat = r'(\n(?:  )?' + name + r': ).*'
    if re.search(pat, body):
        return re.sub(pat, lambda m: m.group(1) + value, body, count=1)
    raise KeyError(name)


def set_rect(rt_id, ap, size, anchor='{x: 0.5, y: 0.5}', pivot='{x: 0.5, y: 0.5}'):
    g = byrt[rt_id]
    b = rt_seg[g]['body']
    b = setf(b, 'm_AnchorMin', anchor)
    b = setf(b, 'm_AnchorMax', anchor)
    b = setf(b, 'm_Pivot', pivot)
    b = setf(b, 'm_AnchoredPosition', '{x: %s, y: %s}' % (ap[0], ap[1]))
    b = setf(b, 'm_SizeDelta', '{x: %s, y: %s}' % (size[0], size[1]))
    rt_seg[g]['body'] = b


def set_font(go_id, size=None, align=None):
    """Text props live under m_FontData with 4-space indent."""
    for s in segs:
        if s['cls'] != 114:
            continue
        if gid_of(field(s['body'], 'm_GameObject')) != go_id:
            continue
        if 'm_FontData:' not in s['body']:
            continue
        b = s['body']
        if size is not None:
            b = re.sub(r'(\n    m_FontSize: )\d+', lambda m: m.group(1) + str(size), b, count=1)
        if align is not None:
            b = re.sub(r'(\n    m_Alignment: )\d+', lambda m: m.group(1) + str(align), b, count=1)
        s['body'] = b
        return


# ---- locate module ----
mod_go = [g for g, n in go_name.items() if n == MODULE][0]
mod_rt = rt_of_go[mod_go]
mod_children = children(mod_rt)
print('module children:', [(c, go_name.get(byrt.get(c))) for c in mod_children])

bg_rt = None
hdr_rt = None
title_rt = None
for c in mod_children:
    nm = go_name.get(byrt.get(c))
    if nm == '框体底':
        bg_rt = c
    elif nm == 'Image (1)':
        hdr_rt = c
    elif nm == 'GameObject (1)':
        title_rt = c

cards = children(hdr_rt)
print('cards under Image (1):', [(c, go_name.get(byrt.get(c))) for c in cards])

# ---- header ----
set_rect(hdr_rt, (0, 196), (390, 62))
go_act[byrt[hdr_rt]] = '1'
go_seg[byrt[hdr_rt]]['body'] = setf(go_seg[byrt[hdr_rt]]['body'], 'm_IsActive', '1')

set_rect(title_rt, (0, 196), (390, 62))
title_text_rt = children(title_rt)[0]
set_rect(title_text_rt, (0, 0), (380, 62))
set_font(byrt[title_text_rt], size=24, align=4)

# ---- card layout ----
ROW1 = [('设备总数', -132, 27, 126, 135), ('在线设备', 0, 27, 126, 135), ('离线设备', 132, 27, 126, 135)]
ROW2 = [('风速', -147, -110, 92, 98), ('一氧化碳', -49, -110, 92, 98),
        ('氧气', 49, -110, 92, 98), ('风压', 147, -110, 92, 98)]

card_rt = {go_name[byrt[c]]: c for c in cards}

for name, cx, cy, w, h in ROW1 + ROW2:
    rt = card_rt[name]
    set_rect(rt, (cx, cy), (w, h))
    g = byrt[rt]
    go_act[g] = '1'
    go_seg[g]['body'] = setf(go_seg[g]['body'], 'm_IsActive', '1')

    small = w < 110
    f_label = 12 if small else 15
    f_data = 22 if small else 30
    f_unit = 10 if small else 13

    for c in children(rt):
        cg = byrt[c]
        cn = go_name.get(cg) or ''
        # identify by current text
        cur = None
        for s in segs:
            if s['cls'] == 114 and gid_of(field(s['body'], 'm_GameObject')) == cg and 'm_Text:' in s['body']:
                cur = dec(field(s['body'], 'm_Text'))
        if cn == 'data' or (cur and cur.strip() == '0'):
            set_rect(c, (-0.04 * w, -0.10 * h), (0.66 * w, 0.40 * h))
            set_font(cg, size=f_data, align=4)
        elif cur == '个':
            set_rect(c, (0.34 * w, -0.26 * h), (0.26 * w, 0.20 * h))
            set_font(cg, size=f_unit, align=3)
        else:
            set_rect(c, (0, 0.30 * h), (w - 8, 0.24 * h))
            set_font(cg, size=f_label, align=4)

# ---- reparent cards to module, fix draw order ----
new_children = [bg_rt, hdr_rt, title_rt] + [card_rt[n] for n, *_ in ROW1 + ROW2]
set_children(mod_rt, new_children)
set_children(hdr_rt, [])

for idx, rt in enumerate(new_children):
    g = byrt[rt]
    b = rt_seg[g]['body']
    b = setf(b, 'm_Father', '{fileID: %d}' % mod_rt)
    b = setf(b, 'm_RootOrder', str(idx))
    rt_seg[g]['body'] = b

# ---- write back ----
out = []
pos = 0
for s in segs:
    out.append(txt[pos:s['start']])
    out.append(s['body'])
    pos = s['end']
out.append(txt[pos:])
io.open(PREFAB, 'w', encoding='utf-8', newline='').write(''.join(out))
print('written. backup at', BACKUP)
