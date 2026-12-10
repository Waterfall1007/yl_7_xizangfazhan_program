"""Re-run the list layout once after Start, then re-log the row positions.

The probe proved the rows exist and stack correctly (y = -16.05 / -48.15 / -80.25) but
their x is off by +107 = half of Content's 214 width: the VerticalLayoutGroup ran while
Content's rect was still 0-wide, and nothing rebuilt it after the width resolved.

Adding LayoutRebuilder.ForceRebuildLayoutImmediate at that point re-lays the rows
against the real 214-wide rect.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"ForceRebuildLayoutImmediate(__rt)" in raw:
    print("already patched")
    raise SystemExit(0)

nl = b"\r\n" if b"\r\n" in raw else b"\n"
old = b"        __logged = true;" + nl + b"        var __cr = (RectTransform)transform;"
if old not in raw:
    print("!! anchor not found")
    i = raw.find(b"void LateUpdate")
    print(raw[i:i + 400])
    raise SystemExit(1)

new = (b"        __logged = true;" + nl +
       b"        var __cr = (RectTransform)transform;" + nl +
       b"        LayoutRebuilder.ForceRebuildLayoutImmediate(__cr);" +
       b"        Canvas.ForceUpdateCanvases();")
raw = raw.replace(old, new, 1)
open(PATH, "wb").write(raw)
print("patched: rebuild added before the probe logs")
i = raw.find(b"void LateUpdate")
print(raw[i:i + 700].decode("gbk", errors="replace"))
