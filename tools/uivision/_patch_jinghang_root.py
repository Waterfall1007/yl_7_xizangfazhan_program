# -*- coding: utf-8 -*-
"""给 JinghangList 增加可配置的根行名字（默认仍为「井巷列表」，不影响其它页面）。"""
import io, sys, time

CS = r"Assets\tools\PullDownList\JinghangList.cs"

src = io.open(CS, encoding="gbk").read()
if "rootName" in src:
    print("已存在 rootName，跳过")
    sys.exit(0)

old_field = "    public Transform HiddenEquipment;"
new_field = "    public Transform HiddenEquipment;\n    public string rootName = \"\u4e95\u5df7\u5217\u8868\";"
if old_field not in src:
    print("!! 找不到字段锚点"); sys.exit(1)
src = src.replace(old_field, new_field, 1)

old_call = 'Init("\u4e95\u5df7\u5217\u8868");'
new_call = "Init(rootName);"
if old_call not in src:
    print("!! 找不到 Init 调用"); sys.exit(1)
src = src.replace(old_call, new_call, 1)

data = src.encode("gbk")
for attempt in range(20):
    try:
        f = io.open(CS, "wb")
        f.write(data)
        f.close()
        print("patched", CS)
        break
    except OSError as e:
        print("retry", attempt, e)
        time.sleep(0.5)
else:
    print("!! 写入失败")
