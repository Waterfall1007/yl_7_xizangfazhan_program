# -*- coding: utf-8 -*-
import re, io, codecs, sys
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


go = {}
for fid, (cls, b) in docs.items():
    if cls == 1:
        go[fid] = dec(field(b, 'm_Name'))

for fid, (cls, b) in docs.items():
    if 'onSelectUI' in b:
        g = gid_of(field(b, 'm_GameObject'))
        print('comp %d cls %d go %s name=%s' % (fid, cls, g, go.get(g)))
