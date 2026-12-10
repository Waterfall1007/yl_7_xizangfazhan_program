"""Give the ore-body list its tree look: parent row at the left margin, children indented.

Design numbers (measured from the SVG):
  row 0  (the parent, 矿体列表): checkbox x = 474.7, label x = 530.8
  row 1+ (mine names, children): checkbox x = 530.0, label x = 571.4
i.e. children are indented 55.3 px, and the parent sits 17.5 px from the box's left edge
(457.2) — the requested left margin.

The rows are clones of one template whose Toggle/Text were centred, so the alignment is
set explicitly: anchors left-top, pivots left-top, anchoredPosition = (offset, -offsetY).
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"__chkChild" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"
anchor = b"            r.localScale = Vector3.one;"
if anchor not in raw:
    print("!! anchor not found")
    raise SystemExit(1)

block = [
    b"            r.localScale = Vector3.one;",
    b"",
    b"            // tree indent: parent hugs the left margin, children +55.3",
    b"            float __chk = (i == 0) ? 11.7f : 67.0f;",
    b"            float __txt = (i == 0) ? 67.8f : 108.4f;",
    b'            var __cp = r.Find("ContentPanel");',
    b"            if (__cp != null)",
    b"            {",
    b'                var __tg = __cp.Find("Toggle") as RectTransform;',
    b"                if (__tg != null)",
    b"                {",
    b"                    __tg.anchorMin = new Vector2(0f, 1f);",
    b"                    __tg.anchorMax = new Vector2(0f, 1f);",
    b"                    __tg.pivot = new Vector2(0f, 1f);",
    b"                    __tg.sizeDelta = new Vector2(19.1f, 19.1f);",
    b"                    __tg.anchoredPosition = new Vector2(__chk, -7.2f);",
    b"                }",
    b'                var __tx = __cp.Find("Text") as RectTransform;',
    b"                if (__tx != null)",
    b"                {",
    b"                    __tx.anchorMin = new Vector2(0f, 1f);",
    b"                    __tx.anchorMax = new Vector2(0f, 1f);",
    b"                    __tx.pivot = new Vector2(0f, 1f);",
    b"                    __tx.sizeDelta = new Vector2(140f, 32.1f);",
    b"                    __tx.anchoredPosition = new Vector2(__txt, 0f);",
    b"                }",
    b"            }",
]
raw = raw.replace(anchor, nl.join(block), 1)
open(PATH, "wb").write(raw)
print("patched: per-row checkbox/label offsets")
i = raw.find(b"void LateUpdate")
print(raw[i:i + 1500].decode("gbk", errors="replace"))
