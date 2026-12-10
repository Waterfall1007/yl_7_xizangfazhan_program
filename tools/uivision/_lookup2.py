import json,os
idx=json.load(open(r"out\guid_index.json",encoding="utf-8-sig"))
keys=["列表框","设备数量统计","header","井巷工程","设备列表"]
for g,p in sorted(idx.items(), key=lambda kv: kv[1]):
    b=os.path.basename(p)
    if any(k in b for k in keys): print(g, b)
