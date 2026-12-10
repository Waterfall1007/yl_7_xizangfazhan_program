"""报警情况 表格斑马纹。

设计稿：偶数行底 rgba(45,115,225,0.24)，奇数行全透明。
行是运行时 Instantiate 出来的，所以在回调循环里按索引给「行底」的 Image 上色。

注意：行底节点的名字是中文「行底」，用 GBK 字节写入以匹配文件编码；其余代码是 ASCII。
"""
PATH = "Assets/Scripts/UIPanel/anquanjichengpingtai/Safe_baojingqingkuang.cs"

raw = open(PATH, "rb").read()
if b"ZEBRA" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"
anchor = b"            game.SetActive(true);"
if anchor not in raw:
    print("!! anchor not found")
    raise SystemExit(1)

row_bg_name = "行底".encode("gbk")
block = nl.join([
    anchor,
    b"            // ZEBRA: rgba(45,115,225,0.24) on even rows, transparent on odd rows",
    b'            var bg = game.transform.Find("' + row_bg_name + b'");',
    b"            if (bg != null)",
    b"            {",
    b"                var img = bg.GetComponent<UnityEngine.UI.Image>();",
    b"                if (img != null) img.color = (i % 2 == 0) ? new Color32(45, 115, 225, 61) : new Color32(0, 0, 0, 0);",
    b"            }",
])
raw = raw.replace(anchor, block, 1)
open(PATH, "wb").write(raw)

text = raw.decode("gbk", errors="replace")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
i = text.find("ZEBRA")
print(text[max(0, i - 300):i + 520])
