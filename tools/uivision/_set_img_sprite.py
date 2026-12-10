# -*- coding: utf-8 -*-
"""Set sprite on the Image of a node (by transform fileID), reporting before/after."""
import io, re, sys
PREF = r'Assets\UIPerfabs\环境panel.prefab'
def load(): return io.open(PREF, encoding='utf-8').read()
def go_of(text, tr):
    i = text.find('--- !u!224 &' + tr + '\n')
    if i < 0:
        i = text.find('--- !u!4 &' + tr + '\n')
    j = text.find('--- !u!', i + 10)
    m = re.search(r'm_GameObject: \{fileID: (\d+)\}', text[i:j])
    return m.group(1) if m else None
def comps(text, go):
    i = text.find('--- !u!1 &' + go + '\n')
    j = text.find('--- !u!', i + 10)
    return re.findall(r'component: \{fileID: (\d+)\}', text[i:j])
def show(text, tr):
    go = go_of(text, tr)
    out = []
    for c in comps(text, go):
        k = text.find('--- !u!114 &' + c + '\n')
        if k < 0: continue
        e = text.find('--- !u!', k + 10)
        m = re.search(r'm_Sprite: (\{[^}]*\})', text[k:e])
        if m: out.append((c, m.group(1)))
    return go, out
def set_sprite(text, tr, guid, pa=None):
    go = go_of(text, tr)
    changed = 0
    for c in comps(text, go):
        k = text.find('--- !u!114 &' + c + '\n')
        if k < 0: continue
        e = text.find('--- !u!', k + 10)
        blk = text[k:e]
        if 'm_Sprite:' not in blk: continue
        nb = re.sub(r'm_Sprite: \{[^}]*\}', 'm_Sprite: {fileID: 21300000, guid: %s, type: 3}' % guid, blk)
        if pa is not None:
            nb = re.sub(r'm_PreserveAspect: \d', 'm_PreserveAspect: %d' % pa, nb)
        text = text[:k] + nb + text[e:]
        changed += 1
        break
    return text, changed
if __name__ == '__main__':
    tr, guid = sys.argv[1], sys.argv[2]
    pa = int(sys.argv[3]) if len(sys.argv) > 3 else None
    t = load()
    go, before = show(t, tr)
    t2, n = set_sprite(t, tr, guid, pa)
    if n:
        io.open(PREF, 'w', encoding='utf-8', newline='\n').write(t2)
    t3 = load()
    go3, after = show(t3, tr)
    print('tr', tr, 'go', go, 'changed', n)
    print('  before', before)
    print('  after ', after)
