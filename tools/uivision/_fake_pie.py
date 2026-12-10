"""临时假数据：让报警统计的饼图/图例先能看到效果。

做法：在 Safe_baojingtongji 里加一个 Start()，用一段写死的 JSON 走原来的
ShebeishuliangCallback —— 流程、环形图 API 全部沿用现有代码，不碰任何取数逻辑。
开关就是文件顶部的 `private const bool FAKE`：改成 false 或删掉这个 Start() 即恢复。

中文名用 \\uXXXX 转义写在字符串里（C# 会还原），这样无论文件是 GBK 还是 UTF-8
都不会写坏编码。
"""
import re
import sys

PATH = "Assets/Scripts/UIPanel/anquanchengpingtai/Safe_baojingtongji.cs"
if not __import__("os").path.exists(PATH):
    import glob
    cand = glob.glob("Assets/**/Safe_baojingtongji.cs", recursive=True)
    PATH = cand[0]

raw = open(PATH, "rb").read()
enc = "utf-8"
try:
    raw.decode("utf-8")
except UnicodeDecodeError:
    enc = "gbk"
    raw.decode("gbk")
if b"FAKE_DATA" in raw:
    print("already patched")
    sys.exit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

# 4 项一组，饼图看得清，图例也够长
FAKE_JSON = (
    '{\\"data\\":['
    '{\\"name\\":\\"\\u4EBA\\u5458\\u5B9A\\u4F4D\\",\\"value1\\":\\"18\\"},'
    '{\\"name\\":\\"\\u5F00\\u505C\\",\\"value1\\":\\"14\\"},'
    '{\\"name\\":\\"\\u77AC\\u65F6\\u6D41\\u91CF\\",\\"value1\\":\\"11\\"},'
    '{\\"name\\":\\"\\u98CE\\u901F\\",\\"value1\\":\\"9\\"},'
    '{\\"name\\":\\"CO\\",\\"value1\\":\\"7\\"},'
    '{\\"name\\":\\"O2\\",\\"value1\\":\\"5\\"},'
    '{\\"name\\":\\"\\u98CE\\u538B\\",\\"value1\\":\\"4\\"}'
    ']}'
)

BODY = nl.join([
    b"    // ===== FAKE_DATA: temporary preview data. Set to false (or delete Start) to restore. =====",
    b"    private const bool FAKE_DATA = true;",
    b"",
    b"    private void Start()",
    b"    {",
    b"        if (!FAKE_DATA) return;",
    b'        string fake = "' + FAKE_JSON.encode("ascii") + b'";',
    b"        ShebeishuliangCallback(fake);",
    b"    }",
    b"",
])

anchor = b"    public Text zongshu;"
if anchor not in raw:
    print("!! anchor not found")
    sys.exit(1)
raw = raw.replace(anchor, anchor + nl + BODY, 1)
open(PATH, "wb").write(raw)

text = raw.decode(enc, errors="replace")
print(f"{PATH}  ({enc})")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
i = text.find("FAKE_DATA")
print(text[max(0, i - 80):i + 620])
