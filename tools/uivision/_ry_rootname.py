# -*- coding: utf-8 -*-
"""给 人员panel 的 JinghangList 组件设置 rootName = 井巷工程（其它 prefab 不动）。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
DOC = "8819643825032274669"   # JinghangList 组件（挂在 井巷List (2)/DeviceList/Image/ScrollRect/Viewport/Content 上）
VALUE = '"\\u4E95\\u5DF7\\u5DE5\\u7A0B"'   # 井巷工程

t = io.open(PREFAB, encoding="utf-8").read()
i = t.index("&" + DOC)
j = t.index("--- ", i)
doc = t[i:j]
if "rootName:" in doc:
    new = re.sub(r"  rootName: .*", "  rootName: " + VALUE, doc, count=1)
else:
    new = doc.replace("  m_EditorClassIdentifier: \n",
                      "  m_EditorClassIdentifier: \n  rootName: " + VALUE + "\n", 1)
out = t[:i] + new + t[j:]
if out != t:
    io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
    print("rootName 已设置")
else:
    print("没有变化（检查锚点）")
