import json,re,sys
sys.path.insert(0,r".")
from prefab_tree import parse, build
P=r"..\..\Assets\UIPerfabs\视频panel.prefab"
docs,_=parse(P); gos,trs=build(docs)
idx=json.load(open(r"out\guid_index.json",encoding="utf-8-sig"))
def path(g):
    return idx.get(g,"?").split("\\")[-1] if g in idx else "?"
targets={"8557736150012820209":"ArrowButton RT","8557736150123331666":"Toggle RT","8557736151596492915":"Background RT","8557736151991817332":"Text RT"}
for fid,label in targets.items():
    t=trs.get(fid)
    if not t: print(label,"missing"); continue
    go=t["go"]; print(f"--- {label} (go {go})")
    for cls,fidc,body in []: pass
for cls,fid,body in []: pass
# walk all components
comps={}
for d in docs:
    pass
