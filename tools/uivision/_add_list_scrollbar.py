"""Clone the ledger's vertical scrollbar into the ore-body list and wire it up.

The list ScrollRect has `m_VerticalScrollbar: {fileID: 0}` and no scrollbar nodes at
all, so the design's thin bar has to be built: clone Scrollbar Vertical -> Sliding
Area -> Handle, repoint the cloned Scrollbar's handle at the cloned child, and point
the ScrollRect at the new Scrollbar.
"""
import re
import subprocess
import sys

sys.path.insert(0, "tools/uivision")
from apply_rect import find, fmt, layout
from prefab_tree import parse

PREFAB = "Assets/UIPerfabs/矿体panel.prefab"
PY = sys.executable

LIST_SR = "6260445428081768706"      # 矿体列表/DeviceList/Image/ScrollRect
TPL_SB = "7521267981264134570"       # 数据台账 Scrollbar Vertical
TPL_SA = "485412021392257242"        # Sliding Area
TPL_HD = "883311251524914005"        # Handle


def clone(tpl, parent, name, index=None):
    args = [PY, "tools/uivision/clone_node.py", PREFAB,
            "--template", tpl, "--parent", parent, "--name", name, "--raycast", "0"]
    if index is not None:
        args += ["--index", str(index)]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
    print("   ", (r.stdout or r.stderr).strip().splitlines()[-1])
    docs, gos, trs, rows, root = layout(PREFAB, 3096, 1204)
    hits = [f for f in rows if rows[f]["name"] == name and rows[f]["parent"] == parent]
    if len(hits) != 1:
        print(f"!! 找不到新建节点 {name} ({len(hits)})")
        sys.exit(1)
    return hits[0]


print("1) Scrollbar Vertical")
sb = clone(TPL_SB, LIST_SR, "Scrollbar Vertical")
print("2) Sliding Area ->", sb)
sa = clone(TPL_SA, sb, "Sliding Area")
print("3) Handle ->", sa)
hd = clone(TPL_HD, sa, "Handle")

docs, gos, trs, rows, root = layout(PREFAB, 3096, 1204)

# 新 Scrollbar 组件（m_HandleRect）与 Handle 的 Image
sb_comp = hd_img = None
sb_go = trs[sb]["go"]
hd_go = trs[hd]["go"]
for did, (cls, body) in docs.items():
    if cls != "114":
        continue
    m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
    if not m:
        continue
    if m.group(1) == sb_go and "m_HandleRect" in body:
        sb_comp = did
    if m.group(1) == hd_go and "m_Sprite:" in body:
        hd_img = did
if not sb_comp or not hd_img:
    print("!! 组件定位失败", sb_comp, hd_img)
    sys.exit(1)

raw = open(PREFAB, encoding="utf-8", errors="replace").read()

# a) 新 Scrollbar 的 handle 指向新 Handle
s = raw.index(f"--- !u!114 &{sb_comp}")
e = raw.find("--- !u!", s + 12)
e = len(raw) if e < 0 else e
blk = raw[s:e]
blk2, n1 = re.subn(r"(m_HandleRect: \{fileID: )-?\d+\}", rf"\g<1>{hd}}}", blk, count=1)
raw = raw[:s] + blk2 + raw[e:]

# b) ScrollRect 指向新 Scrollbar
s = raw.index(f"--- !u!114 &{LIST_SR}") if False else None
# LIST_SR 是 RectTransform，ScrollRect 组件要按 GO 找
lr_go = trs[LIST_SR]["go"]
sr_comp = None
for did, (cls, body) in docs.items():
    if cls == "114" and "m_VerticalScrollbar" in body:
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if m and m.group(1) == lr_go:
            sr_comp = did
s = raw.index(f"--- !u!114 &{sr_comp}")
e = raw.find("--- !u!", s + 12)
e = len(raw) if e < 0 else e
blk = raw[s:e]
blk2, n2 = re.subn(r"(m_VerticalScrollbar: \{fileID: )-?\d+\}", rf"\g<1>{sb_comp}}}", blk, count=1)
raw = raw[:s] + blk2 + raw[e:]

# c) Handle 换成纯色细条
s = raw.index(f"--- !u!114 &{hd_img}")
e = raw.find("--- !u!", s + 12)
e = len(raw) if e < 0 else e
blk = raw[s:e]
blk2 = re.sub(r"m_Sprite: \{fileID: \d+(?:, guid: \w+)?(?:, type: \d+)?\}",
              "m_Sprite: {fileID: 0}", blk, count=1)
blk2 = re.sub(r"^  m_Color: \{r: [\d.]+, g: [\d.]+, b: [\d.]+, a: [\d.]+\}",
              "  m_Color: {r: 0.090196, g: 0.576471, b: 0.976471, a: 1}",  # #1793F9
              blk2, count=1, flags=re.M)
raw = raw[:s] + blk2 + raw[e:]

open(PREFAB, "w", encoding="utf-8", newline="").write(raw)
print(f"handleRect -> {hd}   scrollRect.m_VerticalScrollbar -> {sb_comp}"
      f"   ({n1}/{n2} 处替换)")
