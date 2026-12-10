"""Add two unconditional Debug.Log lines to Kuangti_List.Start().

No exception was reported, so either the new code never compiled or Init() silently
succeeded while Content stayed empty. These logs print the resolved row template and
Content's child count before/after Init, which separates the two cases:

  no log at all        -> Start() is not running (component disabled / stale instance)
  itemPanel=NULL       -> Awake()'s hierarchy lookup failed at runtime
  children 0 -> 0      -> Instantiate produced nothing
  children 0 -> 1      -> the row exists but is invisible (layout/clip issue)
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"[Kuangti_List] Start" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

anchor = b'zanwushuju.SetActive(false);'
if anchor not in raw:
    print("!! anchor not found")
    raise SystemExit(1)

probe = (b'zanwushuju.SetActive(false);' + nl +
         b'        Debug.Log("[Kuangti_List] Start self=" + gameObject.name' +
         b' + " itemPanel=" + (itemPanel == null ? "NULL" : itemPanel.name)' +
         b' + " children=" + transform.childCount);')
raw = raw.replace(anchor, probe, 1)

# 在 catch 之后补一条“Init 之后”的日志
marker = b'if (zanwushuju != null) zanwushuju.SetActive(true); }'
if marker in raw:
    raw = raw.replace(
        marker,
        marker + nl + b'        Debug.Log("[Kuangti_List] after Init children=" + transform.childCount);',
        1,
    )
else:
    print("!! catch marker not found (只加了第一条日志)")

open(PATH, "wb").write(raw)
print("patched", PATH)
i = raw.find(b"private void Start")
print(raw[i:i + 700].decode("gbk", errors="replace"))
