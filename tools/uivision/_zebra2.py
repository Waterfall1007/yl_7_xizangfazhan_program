"""把斑马纹的实现从「按名字找」改成「取行内第一张 Image」，避免中文节点名/本地化差异。

原来：
    var bg = game.transform.Find("行底");
    if (bg != null) { var img = bg.GetComponent<Image>(); if (img != null) img.color = ...; }

改为：
    var img = game.GetComponentInChildren<UnityEngine.UI.Image>(true);
    if (img != null) img.color = ...;

行模板 t (2) 的子节点顺序是：行底(Image) → 监测类型/报警事件/报警时间/处理状态(Text)，
所以 GetComponentInChildren 拿到的第一张 Image 就是行底。
"""
PATH = "Assets/Scripts/UIPanel/anquanjichengpingtai/Safe_baojingqingkuang.cs"

raw = open(PATH, "rb").read()
nl = b"\r\n" if b"\r\n" in raw else b"\n"
name = "行底".encode("gbk")

old = nl.join([
    b'            var bg = game.transform.Find("' + name + b'");',
    b"            if (bg != null)",
    b"            {",
    b"                var img = bg.GetComponent<UnityEngine.UI.Image>();",
    b"                if (img != null) img.color = (i % 2 == 0) ? new Color32(45, 115, 225, 61) : new Color32(0, 0, 0, 0);",
    b"            }",
])
new = nl.join([
    b"            // first Image inside the row = the row background",
    b"            var img = game.GetComponentInChildren<UnityEngine.UI.Image>(true);",
    b"            if (img != null) img.color = (i % 2 == 0) ? new Color32(45, 115, 225, 61) : new Color32(0, 0, 0, 0);",
])

if old not in raw:
    print("!! block not found")
    raise SystemExit(1)

raw = raw.replace(old, new, 1)
open(PATH, "wb").write(raw)
text = raw.decode("gbk", errors="replace")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
i = text.find("ZEBRA")
print(text[max(0, i - 180):i + 380])
