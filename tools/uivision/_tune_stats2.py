# -*- coding: utf-8 -*-
"""Match the design: icon + label + number column, centred hex numbers."""
import io
import re
import shutil

P = r'Assets\UIPerfabs\环境panel.prefab'
shutil.copy2(P, r'_backups\uivision\环境panel.prefab.before_stats_tune4')

txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs.append((int(m.group(2)), m.end(), end))
body = {sid: txt[s:e] for sid, s, e in segs}


def set_field(sid, name, value):
    new, n = re.subn(r'(\n(?:  )?' + name + r': )[^\n]*',
                     lambda m: m.group(1) + str(value), body[sid], count=1)
    assert n == 1, (sid, name)
    body[sid] = new


def set_rt(sid, ap=None, size=None):
    if ap is not None:
        set_field(sid, 'm_AnchoredPosition', '{x: %s, y: %s}' % ap)
    if size is not None:
        set_field(sid, 'm_SizeDelta', '{x: %s, y: %s}' % size)


def set_text(sid, font=None, align=None):
    b = body[sid]
    if font is not None:
        b, n = re.subn(r'm_FontSize: \d+', 'm_FontSize: %d' % font, b, count=1)
        assert n == 1, ('font', sid)
    if align is not None:
        b, n = re.subn(r'm_Alignment: \d+', 'm_Alignment: %d' % align, b, count=1)
        assert n == 1, ('align', sid)
    body[sid] = b


# --- header title ---
set_rt(6805614519396377204, ap=(-16, 210.5))
set_text(2854246940675571723, font=22, align=3)

# --- three stat items: children of the card at (icon_x + 97, 130) ---
ITEMS = [
    # label_rt, data_rt, unit_rt, label_txt, data_txt, unit_txt
    (2570354645188456414, 5906136643506668305, 607352364853558278,
     3625053145318804073, 2751026675238058352, 6593269469613022723),
    (658715664479547005, 5947765995556578998, 7809913409365413931,
     3013622666897830040, 8535863114571291561, 1899304209801587765),
    (6228333192581730059, 2819415997969282843, 4859849541059473739,
     2392160521220643307, 1537151864569481508, 4744198616406973785),
]
for lrt, drt, urt, ltx, dtx, utx in ITEMS:
    set_rt(lrt, ap=(-15, 17), size=(100, 24))
    set_text(ltx, font=16, align=3)
    set_rt(drt, ap=(-67, -16), size=(60, 36))
    set_text(dtx, font=26, align=5)
    set_rt(urt, ap=(-23, -19), size=(24, 24))
    set_text(utx, font=13, align=3)

# --- hexagon cards ---
HEX = [
    (850985620884603448, 3767997095774874786, 2515056256400453938,
     9047461830583897106, 4943234256686197008, 7394857511426352314),
    (3641722728857356859, 4834509178766242962, 2347450477194117782,
     8658464411881624878, 3930294631020075715, 2838073378631353467),
    (5585650416096613349, 10440593597452913, 678832829134602841,
     6648872532662244993, 2018295136833320976, 1352701685321197775),
    (3797259373915516136, 1752072336457824437, 1777643356304700722,
     2861230431678295833, 2754575802898870971, 3214138625751448777),
]
for drt, urt, lrt, dtx, utx, ltx in HEX:
    set_rt(drt, ap=(-12, 18), size=(44, 36))
    set_text(dtx, font=30, align=5)
    set_rt(urt, ap=(24, 13), size=(24, 24))
    set_text(utx, font=14, align=3)
    set_rt(lrt, ap=(0, -22), size=(120, 26))
    set_text(ltx, font=14, align=4)

out, pos = [], 0
for sid, s, e in segs:
    out.append(txt[pos:s])
    out.append(body[sid])
    pos = e
out.append(txt[pos:])
io.open(P, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('tuned ok')
