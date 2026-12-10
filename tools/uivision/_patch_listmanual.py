"""Lay the ore-body list rows out manually instead of trusting Content's layout group.

Measured on device: rows stack correctly in Y (-16.05, -48.15, ... step 32.1) but sit at
x = 0 inside a 214-wide, pivot-0.5 Content, i.e. shifted right by half the width — the
built-in VerticalLayoutGroup computes the horizontal position wrong for this rect, and
a forced rebuild does not help.

So: turn the layout group off and place the rows ourselves. Anchors are set to stretch
horizontally (0,1)-(1,1) with pivot (0.5,1), which makes each row exactly as wide as
Content no matter what the parent's pivot is, and the content height is set to
rows * 32.1 so the ScrollRect scrolls properly.

The pass happens once, in LateUpdate after the rows exist.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"__laid" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"

NEW = nl.join([
    b"    private bool __laid;",
    b"    private const float __rowH = 32.1f;",
    b"",
    b"    void LateUpdate()",
    b"    {",
    b"        if (__laid) return;",
    b"        if (transform.childCount == 0) return;",
    b"        __laid = true;",
    b"",
    b"        var cr = (RectTransform)transform;",
    b"        int n = transform.childCount;",
    b"        for (int i = 0; i < n; i++)",
    b"        {",
    b"            var r = transform.GetChild(i) as RectTransform;",
    b"            if (r == null) continue;",
    b"            r.anchorMin = new Vector2(0f, 1f);",
    b"            r.anchorMax = new Vector2(1f, 1f);",
    b"            r.pivot = new Vector2(0.5f, 1f);",
    b"            r.sizeDelta = new Vector2(0f, __rowH);",
    b"            r.anchoredPosition = new Vector2(0f, -i * __rowH);",
    b"            r.localScale = Vector3.one;",
    b"        }",
    b"        cr.sizeDelta = new Vector2(cr.sizeDelta.x, n * __rowH);",
    b'        Debug.Log("[Kuangti_List] manual layout rows=" + n'
    b' + " contentH=" + cr.sizeDelta.y'
    b' + " row0pos=" + ((RectTransform)transform.GetChild(0)).anchoredPosition);',
    b"    }",
    b"",
])

start = raw.find(b"    private bool __logged;")
if start < 0:
    print("!! probe block not found")
    raise SystemExit(1)
end = raw.rfind(b"}")
raw = raw[:start] + NEW + raw[end:]
open(PATH, "wb").write(raw)
print("replaced probe block with manual layout")
print(raw[-1500:].decode("gbk", errors="replace"))
