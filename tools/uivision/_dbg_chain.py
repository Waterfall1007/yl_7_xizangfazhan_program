import sys
sys.path.insert(0,'tools/uivision')
from prefab_tree import parse, build, root_of
docs,_=parse(sys.argv[1]); gos,trs=build(docs)
root=root_of(trs)
target=sys.argv[2]
def find(fid):
    t=trs[fid]; g=gos.get(t['go'],{})
    if target in (g.get('name') or '') or target in (t.get('text') or ''):
        return fid
    for c in t['children']:
        if c in trs:
            r=find(c)
            if r: return r
    return None
f=find(root)
chain=[]; cur=f
while cur and cur in trs:
    chain.append(cur); cur=trs[cur]['father']
chain.reverse()
for i,fid in enumerate(chain):
    t=trs[fid]; g=gos.get(t['go'],{})
    print(f"{'  '*i}{g.get('name')}  pos={t['pos']} size={t['size']} a=({t['amin']})->({t['amax']}) piv={t['pivot']} scale={t['scale']}")
