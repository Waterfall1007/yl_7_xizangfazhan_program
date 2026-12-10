"""Patch Data_paizhang.cs so the ledger card row swaps its background sprite.

The three card states are one 379x31 image each (开拓/采准/备采 highlighted), so the
row image's sprite has to change with the clicked card. The file is GBK, so everything
is decoded/encoded explicitly; insertions are pure ASCII.
"""
import io
import re
import sys

PATH = "Assets/Scripts/UIPanel/ziyuanshihuapingtai/Data_paizhang.cs"
PATH = "Assets/Scripts/UIPanel/ziyuanshuzihuapingtai/Data_paizhang.cs"

raw = open(PATH, "rb").read()
text = raw.decode("gbk")
nl = "\r\n" if "\r\n" in text else "\n"

if "cardStates" in text:
    print("already patched, nothing to do")
    sys.exit(0)

# 1) 新增两个公开字段（Unity 会在 prefab 里按名字绑定）
old = "    public GameObject item;"
assert old in text, "field anchor not found"
text = text.replace(old, old + nl +
                    "    public Image cardRow;" + nl +
                    "    public Sprite[] cardStates;", 1)

# 2) 三个点击回调里各加一行切换
for idx, var in ((0, "kaituo"), (1, "caizhun"), (2, "beicai")):
    old = "            indexx = %d;" % idx
    assert old in text, "indexx anchor %d not found" % idx
    text = text.replace(old, old + nl + "            SetCardState(%d);" % idx, 1)

# 3) 插入 helper
anchor = "    void Start()"
assert anchor in text, "Start anchor not found"
helper = nl.join([
    "    void SetCardState(int i)",
    "    {",
    "        if (cardRow == null || cardStates == null) return;",
    "        if (i < 0 || i >= cardStates.Length) return;",
    "        if (cardStates[i] == null) return;",
    "        cardRow.sprite = cardStates[i];",
    "    }",
    "",
])
text = text.replace(anchor, helper + anchor, 1)

open(PATH, "wb").write(text.encode("gbk"))
print("patched", PATH, "newlines:", repr(nl))
print("--- 相关行 ---")
for i, line in enumerate(text.split(nl), 1):
    if any(k in line for k in ("cardRow", "cardStates", "SetCardState", "indexx =")):
        print(f"{i:4d} {line}")
