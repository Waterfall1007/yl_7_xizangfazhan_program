"""Restore the expand/collapse arrow on the parent row and wire it to the flat rows.

The arrow is the template's ContentPanel/ArrowButton. It was hidden while I turned the
tree into a flat list, and the built-in toggle logic in ItemPanelBase only works when
rows are nested as children — they are siblings here, so this wires the arrow itself:

  * visible only on row 0 (the parent, 矿体列表)
  * placed between the checkbox and the label (x 34 from the row's left edge)
  * sprite taken from ItemPanel.down / ItemPanel.right
  * click toggles the visibility of rows 1..n and shrinks the scroll content
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"__arrow" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"
anchor = b"        cr.sizeDelta = new Vector2(cr.sizeDelta.x, __padTop + n * __rowH);"
if anchor not in raw:
    print("!! anchor not found")
    raise SystemExit(1)

block = [
    b"        cr.sizeDelta = new Vector2(cr.sizeDelta.x, __padTop + n * __rowH);",
    b"",
    b"        // expand/collapse arrow on the parent row only",
    b"        var __arrow = (RectTransform)null;",
    b"        var __ip = (ItemPanel)null;",
    b"        if (n > 0)",
    b"        {",
    b"            var __root = transform.GetChild(0) as RectTransform;",
    b"            __ip = __root.GetComponent<ItemPanel>();",
    b"            __arrow = __root.Find(\"ContentPanel/ArrowButton\") as RectTransform;",
    b"            for (int k = 1; k < n; k++)",
    b"            {",
    b"                var __c = transform.GetChild(k).Find(\"ContentPanel/ArrowButton\");",
    b"                if (__c != null) __c.gameObject.SetActive(false);",
    b"            }",
    b"        }",
    b"        if (__arrow != null)",
    b"        {",
    b"            __arrow.gameObject.SetActive(true);",
    b"            __arrow.anchorMin = new Vector2(0f, 1f);",
    b"            __arrow.anchorMax = new Vector2(0f, 1f);",
    b"            __arrow.pivot = new Vector2(0f, 1f);",
    b"            __arrow.sizeDelta = new Vector2(20f, 20f);",
    b"            __arrow.anchoredPosition = new Vector2(34f, -6f);",
    b"            var __img = __arrow.GetComponent<Image>();",
    b"            if (__img != null)",
    b"            {",
    b"                __img.enabled = true;",
    b"                __img.color = Color.white;",
    b"                if (__ip != null && __ip.down != null) __img.sprite = __ip.down;",
    b"            }",
    b"            var __btn = __arrow.GetComponent<Button>();",
    b"            if (__btn != null)",
    b"            {",
    b"                var __self = this;",
    b"                __btn.onClick.AddListener(() =>",
    b"                {",
    b"                    bool __on = !__self.transform.GetChild(1).gameObject.activeSelf;",
    b"                    for (int k = 1; k < __self.transform.childCount; k++)",
    b"                        __self.transform.GetChild(k).gameObject.SetActive(__on);",
    b"                    if (__img != null)",
    b"                    {",
    b"                        Sprite __s = __on ? (__ip != null ? __ip.down : null) : (__ip != null ? __ip.right : null);",
    b"                        if (__s != null) __img.sprite = __s;",
    b"                    }",
    b"                    var __cr2 = (RectTransform)__self.transform;",
    b"                    int __vis = 1;",
    b"                    for (int k = 1; k < __self.transform.childCount; k++)",
    b"                        if (__self.transform.GetChild(k).gameObject.activeSelf) __vis++;",
    b"                    __cr2.sizeDelta = new Vector2(__cr2.sizeDelta.x, __padTop + __vis * __rowH);",
    b"                });",
    b"            }",
    b"        }",
]

raw = raw.replace(anchor, nl.join(block), 1)
open(PATH, "wb").write(raw)
print("patched: arrow restored + wired")
t = raw.decode("gbk", errors="replace")
print("braces", t.count("{"), t.count("}"), " parens", t.count("("), t.count(")"))
