import re, io, glob, os
p = 'Assets\\UIPerfabs\\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i+1])] = (int(blocks[i]), blocks[i+2])
def field(body, name):
    m = re.search(r'\n  '+name+r': (.*)', body)
    return m.group(1).strip() if m else None
def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None
go={}; comps={}
for fid,(cls,body) in docs.items():
    if cls==1:
        nm=field(body,'m_Name'); nm=nm[1:-1] if nm and nm.startswith('"') else nm
        go[fid]={'name':nm}
    else:
        g=gid_of(field(body,'m_GameObject'))
        if g and g in go: comps[fid]=(cls,g,body)
name2gid={}
for gid,d in go.items():
    name2gid.setdefault(d['name'],[]).append(gid)
targets=[n for n in name2gid if 'tab条' in n or n=='Changebuttons (1)' or n in ('井巷工程','设备列表')]
for t in targets:
    for gid in name2gid[t]:
        for fid,(cls,g,body) in comps.items():
            if g!=gid: continue
            if cls in (4,224):
                sc=field(body,'m_LocalScale'); sz=field(body,'m_SizeDelta'); piv=field(body,'m_Pivot'); ap=field(body,'m_AnchoredPosition')
                print('%-16s cls=%-4s scale=%s size=%s pivot=%s ap=%s' % (t, cls, sc, sz, piv, ap))
