import sys, re
sys.path.insert(0,"tools/uivision")
from prefab_tree import parse, build
P=r"Assets\UIPerfabs\首页perfab.prefab"
docs,_=parse(P); gos,trs=build(docs)

print("=== 1. 重复的子节点条目 ===")
n=0
for fid,tt in trs.items():
    seen={}
    for c in tt["children"]:
        seen[c]=seen.get(c,0)+1
    for c,k in seen.items():
        if k>1:
            print(f"  !! 父 {fid} ({gos.get(tt['go'],{}).get('name')}) 里 {c} 出现 {k} 次"); n+=1
print(f"  {n} 处")

print("\n=== 2. 同一 transform 被多个父节点列出 ===")
n=0
owners={}
for fid,tt in trs.items():
    for c in tt["children"]:
        owners.setdefault(c,[]).append(fid)
for c,ps in owners.items():
    if len(ps)>1:
        print(f"  !! {c} ({gos.get(trs[c]['go'],{}).get('name') if c in trs else '?'}) 被 {len(ps)} 个父列出: {ps}")
        n+=1
print(f"  {n} 处")

print("\n=== 3. 根节点 m_Father ===")
for fid,tt in trs.items():
    if tt["father"] in ("0",None,""):
        print(f"  根: {fid} ({gos.get(tt['go'],{}).get('name')}) father={tt['father']}")
print(f"  （应只有一个根，且 father=0）")

print("\n=== 4. 组件列表一致性 ===")
n=0
for go,g in gos.items():
    for cf in g.get("comps",[]):
        if cf not in docs:
            print(f"  !! {gos[go].get('name')} 列了不存在的组件 {cf}"); n+=1; continue
        b=docs[cf][1]
        m=re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
        if not m:
            print(f"  !! 组件 {cf} 没有 m_GameObject"); n+=1
        elif m.group(1)!=go:
            print(f"  !! {gos[go].get('name')} 列了组件 {cf}，但该组件属于 {gos.get(m.group(1),{}).get('name')}"); n+=1
print(f"  {n} 处")

print("\n=== 5. 有 m_Father 但父为 None 的 transform ===")
for fid,tt in trs.items():
    if tt["father"] is None:
        print(f"  !! {fid} ({gos.get(tt['go'],{}).get('name')}) father=None")
