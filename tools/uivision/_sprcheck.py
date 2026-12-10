import re, io, glob, os, sys
p = 'Assets\\UIPerfabs\\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i+1])] = (int(blocks[i]), blocks[i+2])

def field(body, name):
    m = re.search(r'\n  '+name+r': (.*)', body)
    return m.group(1).strip() if m else None

go = {}; comps = {}
for fid,(cls,body) in docs.items():
    if cls == 1:
        nm = field(body,'m_Name'); nm = nm[1:-1] if nm and nm.startswith('"') else nm
        go[fid] = {'name': nm, 'comps': [], 'parent': None}
    elif cls == 4:
        g = field(body,'m_GameObject')
        if g: comps[fid] = ('Transform', int(re.search(r'fileID: (-?\d+)', g).group(1)), body)
    elif cls == 224:
        g = field(body,'m_GameObject')
        if g: comps[fid] = ('RectTransform', int(re.search(r'fileID: (-?\d+)', g).group(1)), body)
    elif cls == 114:
        g = field(body,'m_GameObject')
        if g: comps[fid] = ('Text', int(re.search(r'fileID: (-?\d+)', g).group(1)), body)
    elif cls == 222:
        g = field(body,'m_GameObject')
        if g: comps[fid] = ('CanvasRenderer', int(re.search(r'fileID: (-?\d+)', g).group(1)), body)
    else:
        g = field(body,'m_GameObject')
        if g:
            gid = int(re.search(r'fileID: (-?\d+)', g).group(1))
            if gid in go: comps[fid] = ('Mono%d' % cls, gid, body)

for fid,(kind,gid,body) in comps.items():
    if gid in go: go[gid]['comps'].append((kind, fid, body))

# build children order from transforms
child_order = {}
for fid,(kind,gid,body) in comps.items():
    if kind != 'Transform': continue
    kids = []
    m = re.search(r'\n  m_Children:\n((?:  - \{fileID: -?\d+\}\n)+)', body)
    if m:
        kids = [int(x) for x in re.findall(r'fileID: (-?\d+)', m.group(1))]
    child_order[gid] = kids

# guid map
guidmap = {}
for meta in glob.glob('Assets/**/*.png.meta', recursive=True):
    t = io.open(meta, encoding='utf-8', errors='replace').read(400)
    m = re.search(r'guid: ([0-9a-f]{32})', t)
    if m: guidmap[m.group(1)] = os.path.basename(meta)[:-5]

# find objects whose name contains tab条
for gid,d in go.items():
    if d['name'] and 'tab条' in d['name']:
        par = None
        for pf,(k2,g2,b2) in comps.items():
            if k2 in ('Transform','RectTransform') and g2==gid:
                m = re.search(r'm_Father: \{fileID: (-?\d+)\}', b2)
                if m: par = int(m.group(1))
        pname = None
        for pf,(k2,g2,b2) in comps.items():
            if pf==par: pname = go[g2]['name']
        sprite = '?'
        for k3,f3,b3 in d['comps']:
            if k3 in ('Image','Mono114'): pass
            m = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})', b3)
            if m: sprite = guidmap.get(m.group(1), m.group(1)[:8])
        print('%-28s parent=%-16s sprite=%s' % (d['name'], pname, sprite))

