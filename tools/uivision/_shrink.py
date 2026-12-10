# -*- coding: utf-8 -*-
"""Shrink the halo and hexagon backgrounds."""
import io
import re
import shutil

P = r'Assets\UIPerfabs\环境panel.prefab'
shutil.copy2(P, r'_backups\uivision\环境panel.prefab.before_shrink')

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


# halo glow: 90x30 -> 64x24
for rt in (7000000000000000121, 7000000000000000141, 7000000000000000161):
    set_rt(rt, size=(64, 24))

# hexagon backgrounds: 144x156 -> 134x146, rows at 0 / -150
HEX = [(158007814682356188, -84, 0), (3721673959993353299, 84, 0),
       (9091294607794893767, -84, -150), (5841678114799278680, 84, -150)]
for rt, x, y in HEX:
    set_rt(rt, ap=(x, y), size=(134, 146))

out, pos = [], 0
for sid, s, e in segs:
    out.append(txt[pos:s])
    out.append(body[sid])
    pos = e
out.append(txt[pos:])
io.open(P, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('shrunk ok')
