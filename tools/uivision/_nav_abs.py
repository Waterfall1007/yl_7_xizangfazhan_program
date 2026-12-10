# -*- coding: utf-8 -*-
"""Compute absolute canvas rects for the scene's 二级按钮 children."""
import re
s = open('Assets/XiZang/Scenes/xz.unity', encoding='utf-8', errors='ignore').read()
docs = {}
for m in re.finditer(r'--- !u!(\d+) &(-?\d+)\n(.*?)(?=\n--- !u!|\Z)', s, re.S):
    docs[m.group(2)] = (m.group(1), m.group(3))
def nm(go):
    d = docs.get(go); 
    if not d: return '?'
    m = re.search(r'm_Name: (.*)', d[1])
    return m.group(1) if m else '?'
def tr_of_go(go):
    for fid,(cls,b) in docs.items():
        if cls == '224' and re.search(r'm_GameObject: \{fileID: %s\}' % go, b):
            return fid
    return None
def num(tr, key, default=0.0):
    m = re.search(r'%s: \{([^}]*)\}' % key, docs[tr][1])
    if not m: return default
    d = dict(re.findall(r'(\w+): (-?[\d.]+)', m.group(1)))
    return d
def abs_rect(tr, parent_size):
    b = docs[tr][1]
    apos = num(tr, 'm_AnchoredPosition')
    size = num(tr, 'm_SizeDelta')
    amin = num(tr, 'm_AnchorMin'); amax = num(tr, 'm_AnchorMax')
    piv = num(tr, 'm_Pivot', {'x':0.5,'y':0.5})
    px, py = float(apos.get('x',0)), float(apos.get('y',0))
    w = parent_size[0]*(float(amax.get('x',1))-float(amin.get('x',0))) + float(size.get('x',0))
    h = parent_size[1]*(float(amax.get('y',1))-float(amin.get('y',0))) + float(size.get('y',0))
    # position relative to parent's pivot-anchored origin (assume parent pivot 0.5 unless known)
    cx = parent_size[0]*(float(amin.get('x',0)) + (float(amax.get('x',1))-float(amin.get('x',0)))*float(piv.get('x',0.5))) + px
    cy = parent_size[1]*(float(amin.get('y',0)) + (float(amax.get('y',1))-float(amin.get('y',0)))*float(piv.get('y',0.5))) + py
    return (cx, cy, w, h, tr)
def chain_rects(go):
    trs = []
    cur = tr_of_go(go)
    while cur:
        trs.append(cur)
        f = re.search(r'm_Father: \{fileID: (\d+)\}', docs[cur][1])
        ftr = f.group(1) if f else '0'
        if ftr == '0': break
        fgo = re.search(r'm_GameObject: \{fileID: (\d+)\}', docs[ftr][1])
        cur = ftr
    return list(reversed(trs))
# find 二级按钮 -> 安全集成平台 1 node
target = None
for go,(cls,b) in docs.items():
    if cls == '1' and 'm_Name: "\\u5B89\\u5168\\u96C6\\u6210\\u5E73\\u53F0 1"' in b:
        target = go
print('target go', target, nm(target))
chain = chain_rects(target)
print('chain', [nm(re.search(r'm_GameObject: \{fileID: (\d+)\}', docs[t][1]).group(1)) + '/' + t for t in chain])
# accumulate from Canvas (assume canvas = 3096x1204 at origin)
pos = (0.0, 0.0)
size = (3096.0, 1204.0)
acc = []
for t in chain:
    x, y, w, h, _ = abs_rect(t, size)
    # convert child-centre in parent space to absolute centre
    pos = (pos[0] + x, pos[1] + y)
    size = (w, h)
    print('  %-24s centre-in-parent=(%.1f,%.1f) size=(%.1f,%.1f)' % (nm(re.search(r'm_GameObject: \{fileID: (\d+)\}', docs[t][1]).group(1)), x, y, w, h))
print('absolute centre of 安全集成平台 1:', pos, 'size', size)
# children
b = docs[chain[-1]][1]
print('children:')
for m in re.finditer(r'- \{fileID: (-?\d+)\}', b):
    c = m.group(1)
    if c not in docs: continue
    cgo = re.search(r'm_GameObject: \{fileID: (\d+)\}', docs[c][1])
    x, y, w, h, _ = abs_rect(c, size)
    cx = pos[0] - size[0]/2 + x if False else pos[0] + x - 0
    print('   %-16s centre-in-parent=(%.1f,%.1f) size=(%.1f,%.1f)' % (nm(cgo.group(1))[:16], x, y, w, h))
    print('      abs-centre=(%.1f,%.1f) abs-rect x %.1f..%.1f  y(from bottom) %.1f..%.1f'
          % (pos[0]+x, pos[1]+y, pos[0]+x-w/2, pos[0]+x+w/2, pos[1]+y-h/2, pos[1]+y+h/2))
