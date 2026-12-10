"""删掉报警情况表格的临时假数据，保留斑马纹。

只删除 FAKE_DATA 常量 + Start()（从注释行到 Start 的收尾 }），
斑马纹那段在 BaojingqingkuangCallback 里，不在删除范围内。
"""
import re

PATH = "Assets/Scripts/UIPanel/anquanjichengpingtai/Safe_baojingqingkuang.cs"
raw = open(PATH, "rb").read()
nl = b"\r\n" if b"\r\n" in raw else b"\n"

if b"FAKE_DATA" not in raw:
    print("no fake data, nothing to do")
    raise SystemExit(0)

start = raw.find(b"    // ===== FAKE_DATA")
if start < 0:
    start = raw.find(b"    private const bool FAKE_DATA")
end = raw.find(b"        BaojingqingkuangCallback(fake);", start)
if start < 0 or end < 0:
    print("!! block boundaries not found")
    raise SystemExit(1)
# 再跨过这一行和 Start() 的收尾 }
end = raw.find(nl, end) + len(nl)
tail = raw[end:end + 40]
close = raw.find(b"    }", end)
end = close + len(b"    }") + len(nl)

removed = raw[start:end].decode("gbk", errors="replace")
raw = raw[:start] + raw[end:]
open(PATH, "wb").write(raw)

text = raw.decode("gbk", errors="replace")
print("已删除:", removed.strip().splitlines()[0][:70], "...")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
print("FAKE_DATA 残留:", "FAKE_DATA" in text)
print("ZEBRA 保留:", "ZEBRA" in text)
print("Start() 残留:", "private void Start" in text)
i = text.find("List<GameObject> games")
print("--- 文件头部 ---")
print(text[i:i + 260])
