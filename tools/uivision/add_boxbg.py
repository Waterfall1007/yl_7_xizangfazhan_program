"""Add the 7 module box backgrounds and align title bars / title texts to the design.

Values come from `out/罗布莎/安全集成平台-安全看板-视频监控查看.svg`:
the box rects are the radial-gradient bodies, the title bar sits 41 px above each body,
and each title's baseline is the bar's vertical centre (16 px font).

The box art lands as a child-0 Image so it renders behind the module's content; the
clone template is `Left/bg/Image (1)` (plain Image, no children).

swap_sprite.py cannot help here: the template's sprite is `{fileID: 0}`, so there is no
existing guid to replace. The sprite line is rewritten directly instead.
"""
import re
import subprocess
import sys

PREFAB = "Assets/UIPerfabs/安全看板.prefab"
TEMPLATE = "Left/bg/Image (1)"

# module path, box sprite guid, box rect (x, y_top, w, h), title bar node name,
# title text node fileID, title text x (design), bar y
MODULES = [
    ("Left/bg/井巷List", "fcdcf81ef3e6e1545bc72295dc5405dd", (28.0, 149.7, 410.3, 340.0),
     "Image", "3242718180624125140", 65.54),
    ("Left/bg/报警类型统计 (1)", "507917f7f6c95a64c9c02d4a8989500a", (450.5, 148.9, 410.0, 193.8),
     "Image (1)", "2578978870384118072", 488.18),
    ("Left/bg/监控设备数量统计", "b8c33057baa7cbf4894b52b31084fa8a", (28.2, 552.2, 410.0, 180.0),
     "Image (1)", "5459979433877598607", 65.83),
    ("Left/bg/监控设备状态统计", "bc9ddba0e1818be44a8eef2a9fcee875", (30.2, 785.5, 410.3, 340.0),
     "Image (1)", "4081202783318732506", 67.73),
    ("Left/bg/报警实时监测", "75e7f7e257b886a49a917712449fd201", (452.5, 392.2, 410.3, 340.0),
     "Image (1)", "4035679477437107088", 490.07),
    ("Left/bg/报警情况", "d3d456d294818504db390e40ce94a77b", (452.5, 785.5, 410.3, 340.0),
     "Image (1)", "1948918887745378267", 490.07),
    ("Right/bg (1)/视频墙", "153205a9836f17b45a8bf731d75dcbe7", (2647.2, 148.2, 408.0, 1011.3),
     "Image (1)", "5678276401313114079", 2684.83),
]

BAR_H = 41.0
TEXT_H = 30.0


def sh(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def set_sprite(node_path, guid):
    """Rewrite m_Sprite on the Image of node_path (handles {fileID: 0})."""
    rc, out = sh("tools/uivision/apply_rect.py", PREFAB, "--list")
    # locate the node's GameObject via the shared layout parser
    sys.path.insert(0, "tools/uivision")
    from apply_rect import layout, find
    docs, gos, trs, rows, root = layout(PREFAB, 3096, 1204)
    hits = find(rows, node_path)
    if len(hits) != 1:
        return f"!! node {node_path!r}: {len(hits)} matches"
    go = trs[hits[0]]["go"]
    raw = open(PREFAB, encoding="utf-8", errors="replace").read()
    changed = 0
    for m in re.finditer(r"--- !u!114 &(\d+)\n", raw):
        st = m.start()
        en = raw.find("--- !u!", st + 12)
        en = len(raw) if en < 0 else en
        blk = raw[st:en]
        g = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", blk)
        if not g or g.group(1) != go:
            continue
        if "fe87c0e1" not in blk:
            continue
        new_blk, n = re.subn(
            r"^  m_Sprite: .*$",
            f"  m_Sprite: {{fileID: 21300000, guid: {guid}, type: 3}}",
            blk, count=1, flags=re.M)
        if n == 0:      # no m_Sprite line at all -> insert after m_Color
            new_blk, n = re.subn(
                r"(^  m_Color: .*$)",
                r"\1\n" + f"  m_Sprite: {{fileID: 21300000, guid: {guid}, type: 3}}",
                blk, count=1, flags=re.M)
        raw = raw[:st] + new_blk + raw[en:]
        changed += n
        break
    if changed == 0:
        return f"!! no Image sprite written for {node_path}"
    open(PREFAB, "w", encoding="utf-8", newline="").write(raw)
    return f"sprite -> {guid[:8]}"


fails = []
for path, guid, box, bar_name, text_fid, text_x in MODULES:
    print(f"=== {path}")
    rc, out = sh("tools/uivision/clone_node.py", PREFAB, "--template", TEMPLATE,
                 "--parent", path, "--name", "框体底", "--index", "0", "--raycast", "0")
    if rc != 0:
        print("   clone FAILED:", out.strip()[:200])
        fails.append(path + " clone")
        continue
    print("   cloned")
    print("  ", set_sprite(f"{path}/框体底", guid))

    bx, by, bw, bh = box
    rc, out = sh("tools/uivision/apply_rect.py", PREFAB, "--set", f"{path}/框体底",
                 "--rect", f"{bx},{by},{bw},{bh}")
    print("   box:", [l for l in out.splitlines() if "new=" in l][:1])

    rc, out = sh("tools/uivision/apply_rect.py", PREFAB, "--set", f"{path}/{bar_name}",
                 "--rect", f"{bx},{by - BAR_H},412,{BAR_H}")
    print("   bar:", [l for l in out.splitlines() if "new=" in l][:1])

    ty = by - BAR_H + (BAR_H - TEXT_H) / 2.0
    rc, out = sh("tools/uivision/set_text.py", PREFAB, "--node", text_fid,
                 "--rect", f"{text_x},{ty},200,{TEXT_H}", "--fs", "16", "--align", "3")
    print("   text:", [l for l in out.splitlines() if "rect ->" in l or "!!" in l][:2])

print()
rc, out = sh("tools/uivision/check_prefab.py", PREFAB)
print(out.strip().splitlines()[-1] if out.strip() else "check_prefab: no output")
print("fails:", fails or "none")
