"""报警情况 表格的临时假数据（看完还原）。

在 Safe_baojingqingkuang 里加一个 Start()，构造一段和接口同结构的 JSON
（data:[{name,value1,value2,value3}]），直接走原来的 BaojingqingkuangCallback ——
实例化行、填单元格、富文本状态色全部复用现有逻辑。

开关：文件里 `private const bool FAKE_DATA`，改 false 或删掉 Start() 即恢复。
中文用 \\uXXXX 转义，ASCII-only，不会破坏文件编码。
"""
import glob
import os
import sys

PATH = ""
cand = glob.glob("Assets/**/Safe_baojingqingkuang.cs", recursive=True)
if cand:
    PATH = cand[0]
if not PATH or not os.path.exists(PATH):
    print("!! script not found")
    sys.exit(1)

raw = open(PATH, "rb").read()
if b"FAKE_DATA" in raw:
    print("already patched")
    sys.exit(0)
enc = "utf-8"
try:
    raw.decode("utf-8")
except UnicodeDecodeError:
    enc = "gbk"

nl = b"\r\n" if b"\r\n" in raw else b"\n"

# 人员定位 / 一氧化碳 / 二氧化氮 / 风速 ; 欠压 / 超限 / 离线 ; 已处理 / 未处理
ROWS = [
    ("\\u4EBA\\u5458\\u5B9A\\u4F4D", "\\u6B20\\u538B", "2026/10/20 10:24:47", "0"),
    ("\\u4EBA\\u5458\\u5B9A\\u4F4D", "\\u6B20\\u538B", "2026/10/20 10:18:02", "0"),
    ("\\u4E00\\u6C27\\u5316\\u78B3", "\\u8D85\\u9650", "2026/10/20 09:57:31", "1"),
    ("\\u4E8C\\u6C27\\u5316\\u6C2E", "\\u8D85\\u9650", "2026/10/20 09:41:10", "0"),
    ("\\u98CE\\u901F", "\\u79BB\\u7EBF", "2026/10/20 09:22:45", "1"),
    ("\\u4EBA\\u5458\\u5B9A\\u4F4D", "\\u6B20\\u538B", "2026/10/20 08:58:19", "1"),
    ("\\u4E00\\u6C27\\u5316\\u78B3", "\\u8D85\\u9650", "2026/10/20 08:30:06", "0"),
    ("\\u4E8C\\u6C27\\u5316\\u6C2E", "\\u79BB\\u7EBF", "2026/10/20 08:05:52", "1"),
]
items = ",".join(
    '{\\"name\\":\\"%s\\",\\"value1\\":\\"%s\\",\\"value2\\":\\"%s\\",\\"value3\\":\\"%s\\"}' % r
    for r in ROWS
)
FAKE = '{\\"data\\":[' + items + ']}'

BODY = nl.join([
    b"    // ===== FAKE_DATA: temporary preview rows. Set false / delete Start to restore. =====",
    b"    private const bool FAKE_DATA = true;",
    b"",
    b"    private void Start()",
    b"    {",
    b"        if (!FAKE_DATA) return;",
    b'        string fake = "' + FAKE.encode("ascii") + b'";',
    b"        BaojingqingkuangCallback(fake);",
    b"    }",
    b"",
])

anchor = b"    List<GameObject> games = new List<GameObject>();//"
i = raw.find(anchor)
if i < 0:
    anchor = b"    public Transform paernts;"
    i = raw.find(anchor)
    if i < 0:
        print("!! anchor not found")
        sys.exit(1)
# 插到该行行尾
end = raw.find(nl, i)
raw = raw[:end] + nl + BODY + raw[end:]
open(PATH, "wb").write(raw)

text = raw.decode(enc, errors="replace")
print(f"{PATH}  ({enc})")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
j = text.find("FAKE_DATA")
print(text[max(0, j - 60):j + 900])
