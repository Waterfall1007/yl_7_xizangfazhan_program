"""Attach scroll clipping and the AutoScrollText driver to the 矿山介绍 text container.

The container already carries an Image (it is the mask graphic source), so only a Mask
and the driver component are added. Mask showMaskGraphic=0 keeps the panel transparent
while still clipping the child text.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from prefab_tree import parse, build

P = r"Assets/UIPerfabs/首页perfab.prefab"
MASK_GUID = "31a19414c41e5ae4aae2af33fee712f6"
MASK_TMPL_FID = "841792607118198888"      # 地点选择 Viewport 上的 Mask
SCRIPT_GUID = "ccd23c8e0771edf2403a67f3e99d311e"
BASE = 1886824999700000000

DOC = re.compile(r"^--- !u!(\d+) &(\d+).*$", re.M)


def block_of(src, fid):
    ms = list(DOC.finditer(src))
    for i, m in enumerate(ms):
        if m.group(2) == str(fid):
            return m.start(), (ms[i + 1].start() if i + 1 < len(ms) else len(src))
    raise SystemExit(f"fid {fid} 未找到")


def main() -> int:
    docs, _ = parse(P)
    gos, trs = build(docs)

    text_rt = next((f for f, tt in trs.items()
                    if (tt.get("text") or "").startswith("　　1984")), None)
    if text_rt is None:
        raise SystemExit("找不到正文文本节点")
    cont_rt = trs[text_rt]["father"]
    cont_go = trs[cont_rt]["go"]
    print(f"容器 RT={cont_rt} GO={cont_go} 名称={gos.get(cont_go, {}).get('name')}")

    src = open(P, encoding="utf-8").read()
    NEW_MASK = str(BASE + 1)
    NEW_SCRIPT = str(BASE + 2)
    for v in (NEW_MASK, NEW_SCRIPT):
        if f"&{v}" in src:
            raise SystemExit("fid 冲突 " + v)

    # --- Mask：克隆模板，换宿主，关闭图形绘制 ---
    s, e = block_of(src, MASK_TMPL_FID)
    mask = src[s:e]
    mask = mask.replace(f"--- !u!114 &{MASK_TMPL_FID}", f"--- !u!114 &{NEW_MASK}")
    mask = re.sub(r"m_GameObject: \{fileID: -?\d+\}",
                  f"m_GameObject: {{fileID: {cont_go}}}", mask, count=1)
    mask = re.sub(r"m_ShowMaskGraphic: \d", "m_ShowMaskGraphic: 0", mask, count=1)
    if f"fileID: {cont_go}" not in mask or "m_ShowMaskGraphic: 0" not in mask:
        raise SystemExit("Mask 克隆失败")

    # --- AutoScrollText ---
    script = (
        f"--- !u!114 &{NEW_SCRIPT}\n"
        "MonoBehaviour:\n"
        "  m_ObjectHideFlags: 0\n"
        "  m_CorrespondingSourceObject: {fileID: 0}\n"
        "  m_PrefabInstance: {fileID: 0}\n"
        "  m_PrefabAsset: {fileID: 0}\n"
        f"  m_GameObject: {{fileID: {cont_go}}}\n"
        "  m_Enabled: 1\n"
        "  m_EditorHideFlags: 0\n"
        f"  m_Script: {{fileID: 11500000, guid: {SCRIPT_GUID}, type: 3}}\n"
        "  m_Name: \n"
        "  m_EditorClassIdentifier: \n"
        f"  content: {{fileID: {text_rt}}}\n"
        "  speed: 30\n"
        "  pauseAtEnd: 1.5\n"
    )

    # --- 挂到容器的组件列表 ---
    s, e = block_of(src, cont_go)
    gob = src[s:e]
    mc = re.search(r"m_Component:\n((?:  - component: \{fileID: -?\d+\}\n)+)", gob)
    if not mc:
        raise SystemExit("容器 GO 没有 m_Component 列表")
    gob2 = gob.replace(mc.group(0),
                       mc.group(0)
                       + f"  - component: {{fileID: {NEW_MASK}}}\n"
                       + f"  - component: {{fileID: {NEW_SCRIPT}}}\n", 1)
    src = src[:s] + gob2 + src[e:]

    if not src.endswith("\n"):
        src += "\n"
    src += mask + script
    open(P, "w", encoding="utf-8", newline="\n").write(src)
    print(f"已添加 Mask({NEW_MASK}) + AutoScrollText({NEW_SCRIPT})，content -> {text_rt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
