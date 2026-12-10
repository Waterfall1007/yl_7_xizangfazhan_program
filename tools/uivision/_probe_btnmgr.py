import re,sys
p=r"..\..\Assets\UIPerfabs\视频panel.prefab"
t=open(p,encoding="utf-8").read()
docs=re.split(r"^--- !u!(\d+) &(\d+)", t, flags=re.M)
objs={}
for i in range(1,len(docs),3):
    cls=int(docs[i]); fid=docs[i+1]; body=docs[i+2]
    objs[fid]=(cls,body)
def name_of(fid):
    if fid not in objs: return f"?{fid}"
    cls,body=objs[fid]
    m=re.search(r"m_Name: (.*)",body)
    n=m.group(1).strip().strip('"') if m else ""
    if "\\u" in n:
        n=n.encode().decode("unicode_escape")
    return f"{n or '<noname>'} (cls{cls} {fid})"
# find ButtonManagers
for fid,(cls,body) in objs.items():
    if cls==114 and "5e025b21b68dcf243aed81ae81009c25" in body:
        go=re.search(r"m_GameObject: \{fileID: (\d+)\}",body).group(1)
        print("ButtonManager on", name_of(go))
        for tgt in re.findall(r"m_Target: \{fileID: (\d+)\}",body):
            print("    target:", name_of(tgt))
        for b in re.findall(r"m_BoolArgument: (\d)",body):
            print("    boolArg:", b)
