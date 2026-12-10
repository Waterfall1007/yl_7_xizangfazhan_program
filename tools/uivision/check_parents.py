import sys, re
sys.path.insert(0,"tools/uivision")
from prefab_tree import parse, build
P=r"Assets\UIPerfabs\首页perfab.prefab"
docs,_=parse(P); gos,trs=build(docs)
def path(fid):
    out,cur,g=[],fid,0
    while cur and cur!="0" and g<18:
        t=trs.get(cur)
        if not t: break
        out.append(gos.get(t["go"],{}).get("name","?")); cur=t["father"]; g+=1
    return "/".join(reversed(out))

# 1) 每个 transform 的 m_Father 是否出现在父的 m_Children 里
print("=== A. 子节点声明了父，但父的 m_Children 里没有它 ===")
n1=0
for fid,tt in trs.items():
    f=tt["father"]
    if not f or f=="0": continue
    if f not in trs:
        print(f"  !! {fid} 的父 {f} 不存在  路径={path(fid)[-50:]}"); n1+=1; continue
    if fid not in trs[f]["children"]:
        print(f"  !! {fid} ({gos.get(tt['go'],{}).get('name')}) 父={f} ({gos.get(trs[f]['go'],{}).get('name')}) 不在父的 children 里")
        print(f"      路径={path(fid)[-60:]}"); n1+=1
print(f"  共 {n1} 处")

# 2) 父的 m_Children 里列了某个 fid，但该 fid 的 m_Father 不是它
print("\n=== B. 父的 m_Children 列了子，但子的 m_Father 指向别处 ===")
n2=0
for fid,tt in trs.items():
    for c in tt["children"]:
        if c not in trs:
            print(f"  !! 父 {fid} 的 m_Children 含不存在的 {c}"); n2+=1; continue
        if trs[c]["father"]!=fid:
            print(f"  !! {fid} ({gos.get(tt['go'],{}).get('name')}) 列了子 {c} ({gos.get(trs[c]['go'],{}).get('name')})")
            print(f"      但该子的 m_Father = {trs[c]['father']} ({gos.get(trs.get(trs[c]['father'],{}).get('go'),{}).get('name') if trs[c]['father'] in trs else '?'})")
            print(f"      子的路径={path(c)[-60:]}"); n2+=1
print(f"  共 {n2} 处")
