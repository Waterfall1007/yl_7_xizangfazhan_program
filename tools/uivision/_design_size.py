# -*- coding: utf-8 -*-
"""Resize the stats module to the design geometry (frame 410.3x460 + header, module 500 tall)."""
import io
import re
import shutil

P = r'Assets\UIPerfabs\环境panel.prefab'
shutil.copy2(P, r'_backups\uivision\环境panel.prefab.before_designsize')

txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs.append((int(m.group(2)), m.end(), end))
body = {sid: txt[s:e] for sid, s, e in segs}


def set_field(sid, name, value):
    new, n = re.subn(r'(\n(?:  )?)' + name + r': [^\n]*',
                     lambda m: m.group(1) + name + ': ' + str(value), body[sid], count=1)
    assert n == 1, (sid, name)
    body[sid] = new


def set_rt(sid, ap=None, size=None):
    if ap is not None:
        set_field(sid, 'm_AnchoredPosition', '{x: %s, y: %s}' % ap)
    if size is not None:
        set_field(sid, 'm_SizeDelta', '{x: %s, y: %s}' % size)


MODULE = 7367648203282682310
set_rt(MODULE, ap=(-539.11, -283), size=(410.3, 500))

# frame sits under the header (design: y 39.4..499.4 of a 500-tall module)
set_rt(7830776911570785746, ap=(0, -19.4), size=(410.3, 460))
set_rt(7000000000000000101, ap=(0, 229.5), size=(412, 41))     # header bar
set_rt(7000000000000000111, ap=(-190, 231))                    # header icon
set_rt(6805614519396377204, ap=(-16, 230))                     # title holder

# icon row: icon centre y 167.5, halo sprite 45x41 with its bright ellipse at the bottom
for halo, icon, ix in ((7000000000000000121, 7000000000000000131, -170),
                       (7000000000000000141, 7000000000000000151, -38),
                       (7000000000000000161, 7000000000000000171, 94)):
    set_rt(halo, ap=(ix, 154.9), size=(45, 41))
    set_rt(icon, ap=(ix, 167.5), size=(31, 27))

# three stat cards move up with the taller module
for card, cx in ((2616648077879027002, -73), (8520191785329037449, 59),
                 (2976299513764741986, 191)):
    set_rt(card, ap=(cx, 150))

# hexagons: native sprite size, design row spacing 170
for rt, x, y in ((158007814682356188, -86, 28), (3721673959993353299, 90, 28),
                 (9091294607794893767, -86, -142), (5841678114799278680, 90, -142)):
    set_rt(rt, ap=(x, y), size=(158, 171))

out, pos = [], 0
for sid, s, e in segs:
    out.append(txt[pos:s])
    out.append(body[sid])
    pos = e
out.append(txt[pos:])
io.open(P, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('design size applied')
