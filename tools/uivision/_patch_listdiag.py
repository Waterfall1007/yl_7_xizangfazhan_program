"""Make Kuangti_List.Start() fail loudly instead of leaving the list silently empty.

Right now `Init("矿体列表")` evidently throws (Content ends up with no children) but the
exception never reaches the Console, so there is nothing to diagnose. This wraps that
call: on failure it logs the exception and re-shows the "暂无数据" placeholder.

The file is GBK; the patch is ASCII-only and keeps the Chinese literal as raw bytes.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"__e" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"
lit = "矿体列表".encode("gbk")
old = b'Init("' + lit + b'");'
if old not in raw:
    print("!! pattern not found, first 200 bytes of Start:")
    i = raw.find(b"private void Start")
    print(raw[i:i + 260])
    raise SystemExit(1)

new = (b'try { Init("' + lit + b'"); }' + nl +
       b'        catch (System.Exception __e) { ' +
       b'Debug.LogError("[Kuangti_List] Init failed: " + __e); ' +
       b'if (zanwushuju != null) zanwushuju.SetActive(true); }')
raw = raw.replace(old, new, 1)
open(PATH, "wb").write(raw)
print("patched", PATH)
i = raw.find(b"private void Start")
print(raw[i:i + 620].decode("gbk", errors="replace"))
