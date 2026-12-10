# -*- coding: utf-8 -*-
"""Rebuild the 实时状态统计 module to match the design export.

Layout source: tools/uivision/out/安全集成平台-环境监测-设备列表@2x.png
(module origin at design 1x (29.5, 638.5); converted to prefab centre-origin coords)
"""
import io
import os
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_design_match'
if not os.path.exists(BACKUP):
    shutil.copy2(PREFAB, BACKUP)

raw = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')

ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs.append({'cls': int(m.group(1)), 'id': int(m.group(2)),
                 'start': m.end(), 'end': end, 'body': raw[m.end():end]})
by_id = {s['id']: s for s in segs}

GO_T = by_id[606614577075241623]['body']
RT_T = by_id[7830776911570785746]['body']
CR_T = by_id[1964922987398531817]['body']
IMG_T = by_id[5709396271624801288]['body']

GUID = {
    'bar': '4b03f25e542e8084e8aafe5efc3621e9',
    'hdr_icon': 'c299a949524aa9243b66492069b3e0e8',
    'cam': 'a190579542f377544b7a1c6a6b4a5057',
    'cam_a': 'aa0547d5237a7fd478c91a294c3f1d26',
    'off': 'df8c1f22df7d2b24a96045fcc84b8e2f',
    'halo': '6fd009b090674a9498c8497542b3377c',
    'hex': '08e41b97c40bc72409fffb96415d38e6',
}

new_segs = []


def set_field(body, name, value):
    return re.sub(r'(\n(?:  )?' + name + r': )[^\n]*', lambda m: m.group(1) + value, body, count=1)


def set_children(body, ids):
    lines = body.split('\n')
    out, i, done = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if not done and ln.strip() == 'm_Children:':
            out.append('  m_Children: []' if not ids else '  m_Children:')
            for cid in ids:
                out.append('  - {fileID: %d}' % cid)
            done = True
            i += 1
            while i < len(lines) and lines[i].startswith('  - {fileID:'):
                i += 1
            continue
        out.append(ln)
        i += 1
    return '\n'.join(out)


def new_image(name, parent_rt, ap, size, sprite_key, ids):
    go, rt, cr, img = ids
    gob = set_field(GO_T, 'm_Name', name)
    gob = re.sub(r'  m_Component:\n(?:  - component: \{fileID: -?\d+\}\n)+',
                 '  m_Component:\n  - component: {fileID: %d}\n  - component: {fileID: %d}\n'
                 '  - component: {fileID: %d}\n' % (rt, cr, img), gob)
    rtb = set_field(RT_T, 'm_GameObject', '{fileID: %d}' % go)
    rtb = set_children(rtb, [])
    rtb = set_field(rtb, 'm_Father', '{fileID: %d}' % parent_rt)
    rtb = set_field(rtb, 'm_AnchorMin', '{x: 0.5, y: 0.5}')
    rtb = set_field(rtb, 'm_AnchorMax', '{x: 0.5, y: 0.5}')
    rtb = set_field(rtb, 'm_AnchoredPosition', '{x: %g, y: %g}' % ap)
    rtb = set_field(rtb, 'm_SizeDelta', '{x: %g, y: %g}' % size)
    rtb = set_field(rtb, 'm_Pivot', '{x: 0.5, y: 0.5}')
    crb = set_field(CR_T, 'm_GameObject', '{fileID: %d}' % go)
    imgb = set_field(IMG_T, 'm_GameObject', '{fileID: %d}' % go)
    imgb = set_field(imgb, 'm_Sprite', '{fileID: 21300000, guid: %s, type: 3}' % GUID[sprite_key])
    new_segs.extend([(1, go, gob), (224, rt, rtb), (222, cr, crb), (114, img, imgb)])
    return rt


def edit(seg_id, **kw):
    s = by_id[seg_id]
    for k, v in kw.items():
        s['body'] = set_field(s['body'], k, v)


def edit_text(seg_id, size=None, align=None, text=None):
    s = by_id[seg_id]
    b = s['body']
    if size is not None:
        b = re.sub(r'(\n    m_FontSize: )\d+', lambda m: m.group(1) + str(size), b, count=1)
    if align is not None:
        b = re.sub(r'(\n    m_Alignment: )\d+', lambda m: m.group(1) + str(align), b, count=1)
    if text is not None:
        b = re.sub(r'(\n  m_Text: )[^\n]*', lambda m: m.group(1) + text, b, count=1)
    s['body'] = b


def components(go_id):
    return [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', by_id[go_id]['body'])]


def hide_image(seg_id):
    s = by_id[seg_id]
    s['body'] = re.sub(r'(\n  m_Color: )\{[^}]*\}',
                       lambda m: m.group(1) + '{r: 1, g: 1, b: 1, a: 0}', s['body'], count=1)


def set_sprite(seg_id, key):
    s = by_id[seg_id]
    s['body'] = set_field(s['body'], 'm_Sprite', '{fileID: 21300000, guid: %s, type: 3}' % GUID[key])


MODULE_RT = 7367648203282682310
UNIT = r'"\u4E2A"'

# ---- header ---------------------------------------------------------------
hdr_bar = new_image('标题条', MODULE_RT, (0, 209.5), (412, 41), 'bar',
                    (7000000000000000100, 7000000000000000101, 7000000000000000102, 7000000000000000103))
hdr_icon = new_image('标题图标', MODULE_RT, (-190, 211.5), (45, 43), 'hdr_icon',
                     (7000000000000000110, 7000000000000000111, 7000000000000000112, 7000000000000000113))

edit(6805614519396377204, m_AnchoredPosition='{x: -46, y: 210.5}', m_SizeDelta='{x: 240, y: 30}')
edit(8081085427857820435, m_AnchoredPosition='{x: 0, y: 0}', m_SizeDelta='{x: 240, y: 30}')
edit_text(8081085427857820435, size=22, align=3)

# ---- stat items -----------------------------------------------------------
STATS = [
    (2616648077879027002, 3746006346201653300, 2570354645188456414, 5906136643506668305,
     607352364853558278, -138, -170, 'cam'),
    (8520191785329037449, 7306760493615942760, 658715664479547005, 5947765995556578998,
     7809913409365413931, -6, -38, 'cam_a'),
    (2976299513764741986, 9056701731729850294, 6228333192581730059, 2819415997969282843,
     4859849541059473739, 126, 94, 'off'),
]
halo_ids = [(7000000000000000120, 7000000000000000121, 7000000000000000122, 7000000000000000123),
            (7000000000000000140, 7000000000000000141, 7000000000000000142, 7000000000000000143),
            (7000000000000000160, 7000000000000000161, 7000000000000000162, 7000000000000000163)]
icon_ids = [(7000000000000000130, 7000000000000000131, 7000000000000000132, 7000000000000000133),
            (7000000000000000150, 7000000000000000151, 7000000000000000152, 7000000000000000153),
            (7000000000000000170, 7000000000000000171, 7000000000000000172, 7000000000000000173)]

halo_rts, icon_rts = [], []
for i, (card, go, label, data, unit, tx, ix, spr) in enumerate(STATS):
    edit(card, m_AnchoredPosition='{x: %g, y: 130}' % (tx + 65), m_SizeDelta='{x: 130, y: 70}')
    edit(label, m_AnchoredPosition='{x: 0, y: 17}', m_SizeDelta='{x: 130, y: 24}')
    edit(data, m_AnchoredPosition='{x: -37, y: -17}', m_SizeDelta='{x: 56, y: 36}')
    edit(unit, m_AnchoredPosition='{x: 8, y: -19}', m_SizeDelta='{x: 30, y: 24}')
    edit_text(label, size=16, align=3)
    edit_text(data, size=26, align=3)
    edit_text(unit, size=14, align=3, text=UNIT)
    for cid in components(go):
        if by_id[cid]['cls'] == 114 and 'm_Sprite' in by_id[cid]['body']:
            hide_image(cid)
    halo_rts.append(new_image('光环', MODULE_RT, (ix, 122), (90, 30), 'halo', halo_ids[i]))
    icon_rts.append(new_image('图标', MODULE_RT, (ix, 142), (31, 27), spr, icon_ids[i]))

# ---- hexagon cards --------------------------------------------------------
HEX = [
    (158007814682356188, 1962429811965059704, 2515056256400453938, 850985620884603448,
     3767997095774874786, -84, -4),
    (3721673959993353299, 528630142340040040, 2347450477194117782, 3641722728857356859,
     4834509178766242962, 84, -4),
    (9091294607794893767, 6745383796620217285, 678832829134602841, 5585650416096613349,
     10440593597452913, -84, -152),
    (5841678114799278680, 6821249304321351986, 1777643356304700722, 3797259373915516136,
     1752072336457824437, 84, -152),
]
for card, go, label, data, unit, cx, cy in HEX:
    edit(card, m_AnchoredPosition='{x: %g, y: %g}' % (cx, cy), m_SizeDelta='{x: 144, y: 156}')
    edit(label, m_AnchoredPosition='{x: 0, y: -16}', m_SizeDelta='{x: 130, y: 26}')
    edit(data, m_AnchoredPosition='{x: -16, y: 16}', m_SizeDelta='{x: 80, y: 36}')
    edit(unit, m_AnchoredPosition='{x: 42, y: 14}', m_SizeDelta='{x: 24, y: 24}')
    edit_text(label, size=18, align=4)
    edit_text(data, size=30, align=5)
    edit_text(unit, size=16, align=3, text=UNIT)
    for cid in components(go):
        if by_id[cid]['cls'] == 114 and 'm_Sprite' in by_id[cid]['body']:
            set_sprite(cid, 'hex')

# ---- module children order ------------------------------------------------
order = [7830776911570785746, hdr_bar, hdr_icon, 6805614519396377204, 4604307147349680314]
order += [r for pair in zip(halo_rts, icon_rts) for r in pair]
order += [2616648077879027002, 8520191785329037449, 2976299513764741986]
order += [158007814682356188, 3721673959993353299, 9091294607794893767, 5841678114799278680]
by_id[MODULE_RT]['body'] = set_children(by_id[MODULE_RT]['body'], order)

# ---- serialise ------------------------------------------------------------
out, pos = [], 0
for s in segs:
    out.append(raw[pos:s['start']])
    out.append(s['body'])
    pos = s['end']
out.append(raw[pos:])
head = ''.join(out)
if not head.endswith('\n'):
    head += '\n'
extra = ''.join('--- !u!%d &%d\n' % (c, i) + b for c, i, b in new_segs)
io.open(PREFAB, 'w', encoding='utf-8', newline='').write(head + extra)
print('rebuilt; new objects =', len(new_segs) // 4)
