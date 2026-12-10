"""Point the list's arrow at the generated sprites and place it per the design.

Design: chevron bbox (505.7,186.9) 18.9 x 9.4 -> its centre is (515.15,191.6); the
generated sprite is an 18.9x18.9 canvas with the shape centred, so the RectTransform is
18.9x18.9 at (505.7,182.15). Offsets from the row's top-left (463,174): (42.7, 8.15).
"""
import re

SCRIPT = "Assets/tools/PullDownList/Kuangti_List.cs"
PREFAB = "Assets/UIPerfabs/矿体panel.prefab"
GUID_DOWN = "18c41eb35b357d9d739eb29e3298cb40"
GUID_RIGHT = "06d82ccab0a446199753bec389ab4c6c"

# ---- 1) script ----
raw = open(SCRIPT, "rb").read()
nl = b"\r\n" if b"\r\n" in raw else b"\n"

if b"public Sprite arrowDown" not in raw:
    anchor = b"    public Transform HiddenEquipment;"
    if anchor not in raw:
        print("!! field anchor missing")
        raise SystemExit(1)
    raw = raw.replace(
        anchor,
        anchor + nl + b"    public Sprite arrowDown;" + nl + b"    public Sprite arrowRight;",
        1)

reps = [
    (b"__arrow.sizeDelta = new Vector2(20f, 20f);",
     b"__arrow.sizeDelta = new Vector2(18.9f, 18.9f);"),
    (b"__arrow.anchoredPosition = new Vector2(34f, -6f);",
     b"__arrow.anchoredPosition = new Vector2(42.7f, -8.15f);"),
    (b"if (__ip != null && __ip.down != null) __img.sprite = __ip.down;",
     b"Sprite __dn = arrowDown != null ? arrowDown : (__ip != null ? __ip.down : null);"
     b" if (__dn != null) __img.sprite = __dn;"),
    (b"Sprite __s = __on ? (__ip != null ? __ip.down : null) : (__ip != null ? __ip.right : null);",
     b"Sprite __rt = arrowRight != null ? arrowRight : (__ip != null ? __ip.right : null);"
     b" Sprite __s = __on ? __dn : __rt;"),
]
for old, new in reps:
    if old not in raw:
        print("!! not found:", old.decode("ascii", "replace")[:70])
        raise SystemExit(1)
    raw = raw.replace(old, new, 1)

open(SCRIPT, "wb").write(raw)
t = raw.decode("gbk", errors="replace")
print(f"script patched: braces {t.count('{')}/{t.count('}')}  parens {t.count('(')}/{t.count(')')}")

# ---- 2) prefab fields ----
p = open(PREFAB, encoding="utf-8", errors="replace").read()
if "arrowDown" in p:
    print("prefab already wired")
    raise SystemExit(0)

st = p.index("--- !u!114 &2246545629144784940")
en = p.find("--- !u!", st + 12)
en = len(p) if en < 0 else en
blk = p[st:en]
m = re.search(r"^  itemPanel: \{[^}]*\}\n", blk, re.M)
if not m:
    print("!! itemPanel line missing")
    raise SystemExit(1)
inject = (
    f"  arrowDown: {{fileID: 21300000, guid: {GUID_DOWN}, type: 3}}\n"
    f"  arrowRight: {{fileID: 21300000, guid: {GUID_RIGHT}, type: 3}}\n"
)
blk = blk[: m.end()] + inject + blk[m.end():]
p = p[:st] + blk + p[en:]
open(PREFAB, "w", encoding="utf-8", newline="").write(p)
print("prefab: arrowDown / arrowRight wired")
