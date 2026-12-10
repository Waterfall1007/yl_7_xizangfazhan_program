"""Restore the chevron's expand/collapse rotation on the 井巷 tree.

The template's ArrowButton has no DOTween component (only RectTransform/CanvasRenderer/
Image/Button), so the old rotate feel is gone and the arrow just swaps look via the
built-in sprite change. This hooks the root row's ArrowButton and rotates the chevron
child with DOTween, keeping ItemPanelBase's open/close behaviour untouched.

Leaf rows are unaffected: their ArrowButton is already switched off by the existing pass.
ASCII-only payload, file stays GBK.
"""
PATH = "Assets/tools/PullDownList/JinghangList.cs"

raw = open(PATH, "rb").read()
if b"__open" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

# 1) using DG.Tweening;
anchor = b"using UnityEngine.UI;"
if anchor not in raw:
    print("!! using anchor missing")
    raise SystemExit(1)
raw = raw.replace(anchor, anchor + nl + b"using DG.Tweening;", 1)

# 2) state flag
flag = b"    private bool __arrowFixed;"
raw = raw.replace(flag, b"    private bool __open = true;" + nl + flag, 1)

# 3) rotation hook after the leaf pass
tail = (b'            if (tx != null) tx.anchoredPosition = new Vector2(tx.anchoredPosition.x - 13.87f, tx.anchoredPosition.y);'
        + nl + b"        }")
if tail not in raw:
    print("!! tail anchor missing")
    raise SystemExit(1)

hook = nl.join([
    tail,
    b"",
    b"        // rotate the chevron when expanding / collapsing",
    b"        var rootIp = transform.GetChild(0);",
    b'        var rArrow = rootIp.Find("ContentPanel/ArrowButton");',
    b'        var rChev = rArrow != null ? rArrow.Find("chevron") : null;',
    b"        var rBtn = rArrow != null ? rArrow.GetComponent<Button>() : null;",
    b"        if (rChev != null && rBtn != null)",
    b"        {",
    b"            Transform cv = rChev;",
    b"            rBtn.onClick.AddListener(() =>",
    b"            {",
    b"                __open = !__open;",
    b"                cv.DOLocalRotate(new Vector3(0f, 0f, __open ? 0f : -90f), 0.25f);",
    b"            });",
    b"        }",
])
raw = raw.replace(tail, hook, 1)
open(PATH, "wb").write(raw)

t = raw.decode("gbk", errors="replace")
print("braces", t.count("{"), t.count("}"), " parens", t.count("("), t.count(")"))
i = t.find("void LateUpdate")
print(t[i:i + 1600])
