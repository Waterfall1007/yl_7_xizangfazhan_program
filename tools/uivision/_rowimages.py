# -*- coding: utf-8 -*-
"""List every Image on/near the tab row (y around the bar) with sprite name."""
import re, io, codecs, glob, os
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i + 1])] = (int(blocks[i]), blocks[i + 2])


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


go, act = {}, {}
for fid, (cls, b) in docs.items():
    if cls == 1:
        go[fid] = dec(field(b, 'm_Name'))
        act[fid] = field(b, 'm_IsActive')

father, rt = {}, {}
for fid, (cls, b) in docs.items():
    if cls in (4, 224):
        g = gid_of(field(b, 'm_GameObject'))
        f = gid_of(field(b, 'm_Father'))
        if g:
            father[g] = f
            rt[g] = b


def path(g):
    out, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        out.append(go[cur])
        cur = father.get(cur)
    return '/'.join(reversed(out))


guidmap = {}
for meta in glob.glob('Assets/**/*.png.meta', recursive=True):
    t = io.open(meta, encoding='utf-8', errors='replace').read(400)
    m = re.search(r'guid: ([0-9a-f]{32})', t)
    if m:
        guidmap[m.group(1)] = os.path.basename(meta)[:-5]

print('%-62s %-8s %-16s %s' % ('path', 'act', 'sizeDelta', 'sprite'))
for fid, (cls, b) in docs.items():
    if 'm_Sprite:' not in b:
        continue
    g = gid_of(field(b, 'm_GameObject'))
    if g not in go:
        continue
    r = rt.get(g)
    sd = field(r, 'm_SizeDelta') if r else None
    m = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})', b)
    spr = guidmap.get(m.group(1), '?') if m else 'none'
    if spr == 'none':
        continue
    sdv = re.search(r'x: ([-\d.]+), y: ([-\d.]+)', sd or '')
    w = float(sdv.group(1)) if sdv else 0
    if w > 300:
        print('%-62s %-8s %-16s %s' % (path(g)[:62], act.get(g), sd, spr))
