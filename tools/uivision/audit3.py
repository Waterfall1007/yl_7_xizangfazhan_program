import re
from collections import defaultdict
P=r"Assets\UIPerfabs\首页perfab.prefab"
txt=open(P,encoding="utf-8").read()
blocks={}
for m in re.finditer(r"^--- !u!(\d+) &(\d+)[^\n]*\n", txt, re.M):
    start=m.end(); nxt=re.search(r"^--- !u!\d+ &\d+", txt[start:], re.M)
    blocks[m.group(2)]=(m.group(1), txt[start:start+nxt.start()] if nxt else txt[start:])

# GO 的组件列表
go2comps={}
for fid,(cls,body) in blocks.items():
    if cls!="1": continue
    comps=re.findall(r"- component: \{fileID: (-?\d+)\}", body)
    go2comps[fid]=comps
print(f"GO 数 = {len(go2comps)}")
n1=n2=n3=0
for go,comps in go2comps.items():
    name=re.search(r"m_Name: (.*)", blocks[go][1])
    if len(comps)!=len(set(comps)):
        print(f"  !! {name.group(1) if name else go} 组件列表有重复"); n1+=1
    for c in comps:
        if c not in blocks:
            print(f"  !! {name.group(1) if name else go} 列了不存在的组件 {c}"); n2+=1; continue
        mm=re.search(r"m_GameObject: \{fileID: (-?\d+)\}", blocks[c][1])
        if not mm or mm.group(1)!=go:
            print(f"  !! {name.group(1) if name else go} 列了组件 {c}，但组件属于 {mm.group(1) if mm else '?'}"); n3+=1
print(f"  重复={n1}  不存在={n2}  归属不符={n3}")

# 反向：组件是否被其 GO 列出
print("\n反向：组件没被自己 GO 列出：")
cnt=0
for fid,(cls,body) in blocks.items():
    if cls not in ("114","222","224","4"): continue
    mm=re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
    if not mm: 
        print(f"  !! 组件 {fid} 无 m_GameObject"); cnt+=1; continue
    go=mm.group(1)
    if go not in go2comps:
        print(f"  !! 组件 {fid} 的 GO {go} 不是 GameObject 文档"); cnt+=1; continue
    if fid not in go2comps[go]:
        nm=re.search(r"m_Name: (.*)", blocks[go][1])
        print(f"  !! 组件 {fid} (cls {cls}) 未被 GO「{nm.group(1) if nm else go}」列出"); cnt+=1
print(f"  {cnt} 处")
