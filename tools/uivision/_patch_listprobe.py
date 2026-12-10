"""Add a one-shot LateUpdate probe to Kuangti_List.

Start() proves the rows exist (children=1) but nothing renders, so the next question is
*where* the rows ended up and whether they are active. LateUpdate runs after Start and
after the layout rebuild, so the numbers printed here are the final ones Unity used:
name / activeSelf / anchoredPosition / sizeDelta / parent, for the first three rows,
plus the content rect.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"__logged" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

block = nl.join([
    b"    private bool __logged;",
    b"    void LateUpdate()",
    b"    {",
    b"        if (__logged) return;",
    b"        __logged = true;",
    b'        var __cr = (RectTransform)transform;',
    b'        Debug.Log("[Kuangti_List] LATE content children=" + transform.childCount'
    b' + " rect=" + __cr.rect + " pos=" + __cr.anchoredPosition'
    b' + " activeInHierarchy=" + gameObject.activeInHierarchy);',
    b'        for (int k = 0; k < transform.childCount && k < 3; k++)',
    b"        {",
    b'            var r = transform.GetChild(k) as RectTransform;',
    b'            Debug.Log("[Kuangti_List] LATE row" + k + "=" + r.name'
    b' + " active=" + r.gameObject.activeSelf'
    b' + " activeInHier=" + r.gameObject.activeInHierarchy'
    b' + " pos=" + r.anchoredPosition + " size=" + r.sizeDelta'
    b' + " scale=" + r.localScale + " parent=" + r.parent.name);',
    b"        }",
    b"    }",
    b"",
])

# 插到类最后一个 } 之前
idx = raw.rfind(b"}")
if idx < 0:
    print("!! closing brace not found")
    raise SystemExit(1)
raw = raw[:idx] + block + raw[idx:]
open(PATH, "wb").write(raw)
print("patched, tail:")
print(raw[-1400:].decode("gbk", errors="replace"))
