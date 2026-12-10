"""Hide the expand chevron on leaf rows of the 井巷 tree.

All rows are clones of one template, so every row carries ContentPanel/ArrowButton. The
design only shows the chevron on nodes that actually have children. This appends a
one-shot LateUpdate that runs after Start() has created the rows and switches the arrow
off wherever no ItemPanelBase child exists.

Non-invasive: the original Start()/SBList behaviour is untouched, and the pass runs once.
The file is GBK; the payload is ASCII-only.
"""
PATH = "Assets/tools/PullDownList/JinghangList.cs"

raw = open(PATH, "rb").read()
if b"__arrowFixed" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

BODY = [
    b"    private bool __arrowFixed;",
    b"",
    b"    void LateUpdate()",
    b"    {",
    b"        if (__arrowFixed) return;",
    b"        if (transform.childCount == 0) return;",
    b"        __arrowFixed = true;",
    b"",
    b"        // only nodes that really have children keep the expand arrow",
    b"        var all = GetComponentsInChildren<ItemPanelBase>(true);",
    b"        for (int i = 0; i < all.Length; i++)",
    b"        {",
    b"            var ip = all[i];",
    b"            if (ip == null) continue;",
    b"            bool hasChild = false;",
    b"            for (int k = 0; k < ip.transform.childCount; k++)",
    b"            {",
    b"                if (ip.transform.GetChild(k).GetComponent<ItemPanelBase>() != null) { hasChild = true; break; }",
    b"            }",
    b"            if (hasChild) continue;",
    b'            var ab = ip.transform.Find("ContentPanel/ArrowButton");',
    b"            if (ab != null) ab.gameObject.SetActive(false);",
    b"        }",
    b"    }",
    b"",
]

idx = raw.rfind(b"}")
if idx < 0:
    print("!! class end not found")
    raise SystemExit(1)
raw = raw[:idx] + nl.join(BODY) + raw[idx:]
open(PATH, "wb").write(raw)

t = raw.decode("gbk", errors="replace")
print("appended; braces", t.count("{"), t.count("}"), " parens", t.count("("), t.count(")"))
print(raw[-900:].decode("gbk", errors="replace"))
