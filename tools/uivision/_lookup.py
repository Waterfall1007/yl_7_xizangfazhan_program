import json
idx=json.load(open(r"out\guid_index.json",encoding="utf-8-sig"))
want=["视频监控-井巷工程.png","左上列表header-井巷工程.png","安全集成平台-视频监控-列表框.png","安全集成平台-视频监控-设备数量统计.png","视频监控-设备列表.png","左上列表header-设备列表.png"]
for g,p in idx.items():
    b=p.split("\\")[-1]
    if b in want: print(g, p)
