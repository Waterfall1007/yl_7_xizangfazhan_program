"""Rewrite Kuangti_List.LateUpdate() cleanly (the previous patch had a scope error).

CS0103: __dn was declared inside `if (__img != null) {}` but used in the button lambda.
This version declares the sprites in the enclosing block so the closure can capture them.

Behaviour kept identical to the intended design:
  * rows laid out manually (32.1 high, full width, 9 px top padding)
  * parent row (index 0): checkbox at +11.7, label at +67.8
  * child rows: checkbox at +67.0, label at +108.4   (tree indent)
  * arrow only on the parent: 18.9x18.9 at (+42.7, -8.15), toggles rows 1..n
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
nl = b"\r\n" if b"\r\n" in raw else b"\n"

start = raw.find(b"    void LateUpdate()")
if start < 0:
    print("!! LateUpdate not found")
    raise SystemExit(1)
end = raw.rfind(b"}")
if end <= start:
    print("!! class end not found")
    raise SystemExit(1)

BODY = [
    b"    void LateUpdate()",
    b"    {",
    b"        if (__laid) return;",
    b"        if (transform.childCount == 0) return;",
    b"        __laid = true;",
    b"",
    b"        var cr = (RectTransform)transform;",
    b"        int n = transform.childCount;",
    b"",
    b"        for (int i = 0; i < n; i++)",
    b"        {",
    b"            var r = transform.GetChild(i) as RectTransform;",
    b"            if (r == null) continue;",
    b"            r.anchorMin = new Vector2(0f, 1f);",
    b"            r.anchorMax = new Vector2(1f, 1f);",
    b"            r.pivot = new Vector2(0.5f, 1f);",
    b"            r.sizeDelta = new Vector2(0f, __rowH);",
    b"            r.anchoredPosition = new Vector2(0f, -__padTop - i * __rowH);",
    b"            r.localScale = Vector3.one;",
    b"",
    b"            float chk = (i == 0) ? 11.7f : 67.0f;",
    b"            float txt = (i == 0) ? 67.8f : 108.4f;",
    b"            var cp = r.Find(\"ContentPanel\");",
    b"            if (cp == null) continue;",
    b"",
    b"            var tg = cp.Find(\"Toggle\") as RectTransform;",
    b"            if (tg != null)",
    b"            {",
    b"                tg.anchorMin = new Vector2(0f, 1f);",
    b"                tg.anchorMax = new Vector2(0f, 1f);",
    b"                tg.pivot = new Vector2(0f, 1f);",
    b"                tg.sizeDelta = new Vector2(19.1f, 19.1f);",
    b"                tg.anchoredPosition = new Vector2(chk, -7.2f);",
    b"            }",
    b"            var tx = cp.Find(\"Text\") as RectTransform;",
    b"            if (tx != null)",
    b"            {",
    b"                tx.anchorMin = new Vector2(0f, 1f);",
    b"                tx.anchorMax = new Vector2(0f, 1f);",
    b"                tx.pivot = new Vector2(0f, 1f);",
    b"                tx.sizeDelta = new Vector2(140f, 32.1f);",
    b"                tx.anchoredPosition = new Vector2(txt, 0f);",
    b"            }",
    b"        }",
    b"        cr.sizeDelta = new Vector2(cr.sizeDelta.x, __padTop + n * __rowH);",
    b"",
    b"        // ---- expand / collapse arrow, parent row only ----",
    b"        if (n < 2) return;",
    b"        var root = transform.GetChild(0) as RectTransform;",
    b"        if (root == null) return;",
    b"        var ip = root.GetComponent<ItemPanel>();",
    b"        var arrow = root.Find(\"ContentPanel/ArrowButton\") as RectTransform;",
    b"",
    b"        for (int k = 1; k < n; k++)",
    b"        {",
    b"            var c = transform.GetChild(k).Find(\"ContentPanel/ArrowButton\");",
    b"            if (c != null) c.gameObject.SetActive(false);",
    b"        }",
    b"        if (arrow == null) return;",
    b"",
    b"        arrow.gameObject.SetActive(true);",
    b"        arrow.anchorMin = new Vector2(0f, 1f);",
    b"        arrow.anchorMax = new Vector2(0f, 1f);",
    b"        arrow.pivot = new Vector2(0f, 1f);",
    b"        arrow.sizeDelta = new Vector2(18.9f, 18.9f);",
    b"        arrow.anchoredPosition = new Vector2(42.7f, -8.15f);",
    b"",
    b"        Sprite dn = arrowDown != null ? arrowDown : (ip != null ? ip.down : null);",
    b"        Sprite rt = arrowRight != null ? arrowRight : (ip != null ? ip.right : null);",
    b"",
    b"        var img = arrow.GetComponent<Image>();",
    b"        if (img != null)",
    b"        {",
    b"            img.enabled = true;",
    b"            img.color = Color.white;",
    b"            if (dn != null) img.sprite = dn;",
    b"        }",
    b"",
    b"        var btn = arrow.GetComponent<Button>();",
    b"        if (btn == null) return;",
    b"",
    b"        Transform self = transform;",
    b"        Image imgRef = img;",
    b"        Sprite dnRef = dn;",
    b"        Sprite rtRef = rt;",
    b"        btn.onClick.AddListener(() =>",
    b"        {",
    b"            bool on = !self.GetChild(1).gameObject.activeSelf;",
    b"            int vis = 1;",
    b"            for (int k = 1; k < self.childCount; k++)",
    b"            {",
    b"                self.GetChild(k).gameObject.SetActive(on);",
    b"                if (on) vis++;",
    b"            }",
    b"            if (imgRef != null)",
    b"            {",
    b"                Sprite s = on ? dnRef : rtRef;",
    b"                if (s != null) imgRef.sprite = s;",
    b"            }",
    b"            var crt = (RectTransform)self;",
    b"            crt.sizeDelta = new Vector2(crt.sizeDelta.x, __padTop + vis * __rowH);",
    b"        });",
    b"    }",
    b"",
]

new_raw = raw[:start] + nl.join(BODY) + raw[end:]
open(PATH, "wb").write(new_raw)
t = new_raw.decode("gbk", errors="replace")
print(f"rewritten: braces {t.count('{')}/{t.count('}')}  parens {t.count('(')}/{t.count(')')}")
print("__dn gone:", "__dn" not in t)
