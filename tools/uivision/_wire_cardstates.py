"""Wire the new Data_paizhang fields (cardRow / cardStates) in the prefab YAML.

Unity binds public fields by name, so the serialized document only needs entries named
`cardRow` (an Image) and `cardStates` (a Sprite[] of the three card-row states) inside
the Data_paizhang MonoBehaviour.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from apply_rect import block_end, layout
from prefab_tree import parse

PREFAB = "Assets/UIPerfabs/矿体panel.prefab"
SCRIPT_GUID = "a8c284b3daddf63429ec390e6f8653d6"

STATES = [
    ("开拓矿量", "97587dd34c961e949a5dba57e2702ddb"),
    ("采准矿量", "bef4a1086497f494d8ecb90be6b6573d"),
    ("备采矿量", "f55ea43af7cc4d24492d2b833f0c933c"),
]

docs, gos, trs, rows, root = layout(PREFAB, 3096, 1204)

# 1) 卡行底图 的 Image 组件
row_go = None
for fid, t in trs.items():
    if gos.get(t["go"], {}).get("name") == "卡行底图":
        row_go = t["go"]
        break
if not row_go:
    print("!! 卡行底图 not found")
    sys.exit(1)

image_comp = None
for did, (cls, body) in docs.items():
    if cls != "114" or "m_Sprite:" not in body:
        continue
    m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
    if m and m.group(1) == row_go:
        image_comp = did
        break
if not image_comp:
    print("!! 卡行底图 Image component not found")
    sys.exit(1)

# 2) Data_paizhang 组件
comp = None
for did, (cls, body) in docs.items():
    if cls == "114" and SCRIPT_GUID in body:
        comp = did
        break
if not comp:
    print("!! Data_paizhang component not found")
    sys.exit(1)

raw = open(PREFAB, encoding="utf-8", errors="replace").read()
if "cardStates" in raw:
    print("already wired")
    sys.exit(0)

start = raw.index(f"--- !u!114 &{comp}")
end = block_end(raw, start)
block = raw[start:end]
anchor = re.search(r"^  item: \{[^}]*\}\n", block, re.M)
if not anchor:
    print("!! item field not found in script block")
    sys.exit(1)

inject = (
    f"\n  cardRow: {{fileID: {image_comp}}}\n"
    "  cardStates:\n"
    + "".join(f"  - {{fileID: 21300000, guid: {g}, type: 3}}\n" for _, g in STATES)
)
new_block = block[: anchor.end()] + inject + block[anchor.end():]
raw = raw[:start] + new_block + raw[end:]
open(PREFAB, "w", encoding="utf-8", newline="").write(raw)

print(f"cardRow -> Image component {image_comp} (卡行底图)")
for i, (name, g) in enumerate(STATES):
    print(f"cardStates[{i}] -> {name} {g[:8]}")
print("wrote", PREFAB)
