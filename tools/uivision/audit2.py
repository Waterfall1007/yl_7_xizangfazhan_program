import sys, re
sys.path.insert(0,"tools/uivision")
from prefab_tree import parse, build
P=r"Assets\UIPerfabs\首页perfab.prefab"
docs,_=parse(P); gos,trs=build(docs)
print("=== transform 是否在自己的 GO 组件列表里 ===")
n=0
for fid,(cls,b) in docs.items():
    if cls not in ("224","4"): continue
    m=re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
    if not m:
        print(f"  !! transform {fid} 没有 m_GameObject"); n+=1; continue
    go=m.group(1)
    g=gos.get(go)
    if not g:
        print(f"  !! transform {fid} 的 GO {go} 不存在"); n+=1; continue
    if fid not in g.get("comps",[]):
        print(f"  !! transform {fid} 不在 GO {g.get('name')} 的组件列表里"); n+=1
print(f"  {n} 处")

print("\n=== 每个 GO 是否恰好一个 transform 且被登记 ===")
n=0
for go,g in gos.items():
    trs_in=[c for c in g.get("comps",[]) if c in docs and docs[c][0] in ("224","4")]
    if len(trs_in)!=1:
        print(f"  !! {g.get('name')} 有 {len(trs_in)} 个 transform: {trs_in}"); n+=1
print(f"  {n} 处")

print("\n=== 根节点的子列表 vs father=root 的集合 ===")
root="971972945857720263"
listed=set(trs[root]["children"])
actual={f for f,t in trs.items() if t["father"]==root}
print(f"  根列出 {len(listed)} 个, 实际 father=root 的有 {len(actual)} 个")
print(f"  差集: 列出但不在={listed-actual}  在但没列出={actual-listed}")
