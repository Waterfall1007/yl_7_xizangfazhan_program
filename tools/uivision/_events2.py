# -*- coding: utf-8 -*-
import re, io, codecs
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

father = {}
for fid, (cls, b) in docs.items():
    if cls in (4, 224):
        g = gid_of(field(b, 'm_GameObject'))
        f = gid_of(field(b, 'm_Father'))
        if g:
            father[g] = f


def path(g):
    out, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        out.append(go[cur])
        cur = father.get(cur)
    return '/'.join(reversed(out))


# map GO -> owning button name by walking up to a child of Changebuttons
def owner_btn(g):
    cur = g
    seen = set()
    while cur in father and cur not in seen:
        seen.add(cur)
        par = father.get(cur)
        if par in go and go[par] and go[par].startswith('Changebuttons'):
            return go.get(cur)
        cur = par
    return None


for fid, (cls, b) in docs.items():
    if 'onSelectUI' not in b:
        continue
    g = gid_of(field(b, 'm_GameObject'))
    if g not in go:
        continue
    nm = go[g]
    tgt_sel = re.search(r'OnSelectEvent:(.*?)onDeselectUI:', b, flags=re.S)
    tgt_des = re.search(r'OnDeselectEvent:(.*?)OnSelectEvent:', b, flags=re.S)
    def grab(blk):
        if not blk:
            return 'none'
        out = []
        for t, ba in re.findall(r'm_Target: \{fileID: (-?\d+)\}.*?m_BoolArgument: (\d)', blk.group(1), flags=re.S):
            tg = int(t)
            out.append('%s [%s] bool=%s' % (go.get(tg, tg), path(tg), ba))
        return '; '.join(out) or 'none'
    print('%-10s isSel=%s' % (nm, field(b, 'isSelectedState')))
    print('   OnSelect  ->', grab(tgt_sel))
    print('   OnDeselect->', grab(tgt_des))
