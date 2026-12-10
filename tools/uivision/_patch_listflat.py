"""Kuangti_List: build the rows as flat, top-level items instead of nested children.

Why: the list uses SBList, a hierarchical dropdown script. Rows built with
Init(0, name) go through ItemPanelBase.SetItemParent(), which (a) dereferences the
parent row and crashes here — the Unity log shows
    NullReferenceException at ItemPanelBase.cs:193  <- this.transform.parent = parent...
    SBList.Init(int,string) :106 -> Kuangti_List.Start() :35
and (b) hides the row when the parent is collapsed (tree behaviour).

The redesigned panel is a flat list, so rows should use the level-1 overload
Init(name) — it parents straight to the list content and does no collapse logic.

Also guards the 3D-model lookup so the list still fills when no model is loaded.

ASCII-only payloads; the file stays GBK.
"""
PATH = "Assets/tools/PullDownList/Kuangti_List.cs"

raw = open(PATH, "rb").read()
if b"itemPanelList[itemPanelList.Count - 1]" in raw:
    print("already patched")
    raise SystemExit(0)

edits = [
    # 1) 3D 模型可能没加载：Find 前加空判断
    (b"Transform fatherTrans = grandFatherName_trans.Find(fathername);",
     b"Transform fatherTrans = grandFatherName_trans == null ? null : grandFatherName_trans.Find(fathername);"),
    # 2) 平铺：用一级项构造，避免 SetItemParent 的父节点空引用 / 折叠隐藏
    (b"GameObject game = Init(0, fathername);",
     b"Init(fathername);\r\n            GameObject game = itemPanelList[itemPanelList.Count - 1];"),
    # 3) 模型节点可能为 null
    (b"item.game_sctive = fatherTrans.gameObject;",
     b"item.game_sctive = fatherTrans == null ? null : fatherTrans.gameObject;"),
]

for old, new in edits:
    if old not in raw:
        print("!! not found:", old.decode("ascii", "replace"))
        raise SystemExit(1)
    raw = raw.replace(old, new, 1)

open(PATH, "wb").write(raw)
print("patched", PATH)
i = raw.find(b"for (int i = 0; i < FatherData.Count")
print(raw[i:i + 620].decode("gbk", errors="replace"))
