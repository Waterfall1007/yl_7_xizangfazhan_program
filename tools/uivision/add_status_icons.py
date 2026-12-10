"""Add the 在线 / 离线 / 故障 icons to the 监控设备状态统计 module.

Design: three stat columns whose labels sit at x = 100.7 / 241.4 / 382.9 (fs12) with the
count right under them (fs20). The module art has no icons baked in (its top band is
empty), so each column gets a slice image placed to the left of its label:

    icon 30x27, vertically centred on the label+value block (top 821.5)
    x = label_x - 38  ->  62.7 / 203.4 / 344.9

Inserted at child index 1 so the icon sits above the module background (index 0) and
below the title bar / content.
"""
import re
import subprocess
import sys

PREFAB = "Assets/UIPerfabs/安全看板.prefab"
PARENT = "Left/bg/监控设备状态统计"
TEMPLATE = "Left/bg/Image (1)"

ICONS = [
    ("在线图标", "6fa62b355b51766478137b364672139f", (62.7, 821.5)),
    ("离线图标", "df8c1f22df7d2b24a96045fcc84b8e2f", (203.4, 821.5)),
    ("故障图标", "60f65a82c8b44f74dbb881b852d7b133", (344.9, 821.5)),
]
W, H = 30.0, 27.0


def sh(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def set_sprite(node_path, guid):
    sys.path.insert(0, "tools/uivision")
    from apply_rect import layout, find
    docs, gos, trs, rows, root = layout(PREFAB, 3096, 1204)
    hits = find(rows, node_path)
    if len(hits) != 1:
        return f"!! {node_path}: {len(hits)} matches"
    go = trs[hits[0]]["go"]
    raw = open(PREFAB, encoding="utf-8", errors="replace").read()
    for m in re.finditer(r"--- !u!114 &(\d+)\n", raw):
        st = m.start()
        en = raw.find("--- !u!", st + 12)
        en = len(raw) if en < 0 else en
        blk = raw[st:en]
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", blk)
        if not g or g.group(1) != go or "fe87c0e1" not in blk:
            continue
        nb, n = re.subn(r"^  m_Sprite: .*$",
                        f"  m_Sprite: {{fileID: 21300000, guid: {guid}, type: 3}}",
                        blk, count=1, flags=re.M)
        nb = re.sub(r"^  m_Color: .*$", "  m_Color: {r: 1, g: 1, b: 1, a: 1}", nb, count=1, flags=re.M)
        nb = re.sub(r"^  m_RaycastTarget: \d", "  m_RaycastTarget: 0", nb, count=1, flags=re.M)
        open(PREFAB, "w", encoding="utf-8", newline="").write(raw[:st] + nb + raw[en:])
        return f"sprite {guid[:8]}"
    return f"!! no Image for {node_path}"


for name, guid, (x, y) in ICONS:
    rc, out = sh("tools/uivision/clone_node.py", PREFAB, "--template", TEMPLATE,
                 "--parent", PARENT, "--name", name, "--index", "1", "--raycast", "0")
    if rc != 0:
        print(name, "clone failed:", out.strip()[:120])
        continue
    print(name, set_sprite(f"{PARENT}/{name}", guid))
    rc, out = sh("tools/uivision/apply_rect.py", PREFAB, "--set", f"{PARENT}/{name}",
                 "--rect", f"{x},{y},{W},{H}")
    print("   ", [l.strip() for l in out.splitlines() if "new=" in l][:1])

rc, out = sh("tools/uivision/check_prefab.py", PREFAB)
print(out.strip().splitlines()[-1])
