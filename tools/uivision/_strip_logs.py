"""Strip the temporary [Kuangti_List] diagnostic logs from Start().

Keeps the try/catch guard and the manual layout in LateUpdate — only the two
Debug.Log lines that printed itemPanel / child counts are removed.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
nl = b"\r\n" if b"\r\n" in raw else b"\n"
before = raw.count(b"Debug.Log")
before_err = raw.count(b"Debug.LogError")

out = []
for line in raw.split(nl):
    if line.strip().startswith(b'Debug.Log("[Kuangti_List]'):
        continue
    out.append(line)
raw = nl.join(out)
open(PATH, "wb").write(raw)

text = raw.decode("gbk", errors="replace")
print(f"Debug.Log: {before} -> {raw.count(b'Debug.Log')}")
print(f"Debug.LogError 保留: {before_err} -> {raw.count(b'Debug.LogError')}")
print(f"try/catch 保留: {'catch (System.Exception' in text}")
print(f"braces {text.count('{')}/{text.count('}')}  parens {text.count('(')}/{text.count(')')}")
for line in text.split("\n"):
    if "Debug" in line:
        print("  ", line.strip()[:110])
