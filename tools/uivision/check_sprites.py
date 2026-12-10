"""Verify every sprite a prefab references will actually render.

A white box in a screenshot is almost always one of two things, and neither is visible
in the prefab YAML itself:
  * m_Sprite fileID is not 21300000 (should be the sprite sub-asset);
  * the referenced texture's .meta is not imported as a Sprite
    (textureType must be 8, spriteMode 1) so that fileID does not exist at all.

This walks the prefab, resolves each sprite GUID through the project's .meta files and
reports anything that would draw nothing.

Usage:
  python check_sprites.py Assets/UIPerfabs/矿体panel.prefab
"""
import argparse
import os
import re
import sys

SPRITE_REF = re.compile(r"m_Sprite: \{fileID: (-?\d+), guid: (\w+)")
GO = re.compile(r"m_GameObject: \{fileID: (-?\d+)\}")


def meta_index(assets="Assets"):
    idx = {}
    for root, _, files in os.walk(assets):
        for fn in files:
            if not fn.endswith(".png.meta"):
                continue
            p = os.path.join(root, fn)
            try:
                body = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            g = re.search(r"^guid: (\w+)$", body, re.M)
            if not g:
                continue
            tt = re.search(r"^  textureType: (\d+)", body, re.M)
            sm = re.search(r"^  spriteMode: (\d+)", body, re.M)
            idx[g.group(1)] = (
                p[:-5],
                tt.group(1) if tt else "?",
                sm.group(1) if sm else "?",
            )
    return idx


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    a = ap.parse_args()

    from prefab_tree import parse, build

    docs, _ = parse(a.prefab)
    gos, trs = build(docs)
    names = {}
    for fid, t in trs.items():
        names[t["go"]] = gos.get(t["go"], {}).get("name", "?")
    idx = meta_index()

    bad = 0
    seen = {}
    for fid, (cls, body) in docs.items():
        for m in SPRITE_REF.finditer(body):
            fileid, guid = m.group(1), m.group(2)
            if guid.startswith("0000000000000000f"):
                continue  # Unity 内置 UI sprite（UISprite / Background / InputFieldBackground 等）
            if fileid == "0":
                continue
            go = GO.search(body)
            owner = names.get(go.group(1), "?") if go else "?"
            key = (guid, fileid)
            seen.setdefault(key, owner)
            problems = []
            if fileid != "21300000":
                problems.append(f"fileID={fileid} (应为 21300000)")
            if guid not in idx:
                problems.append("找不到 .meta")
            else:
                path, tt, sm = idx[guid]
                if tt != "8" or sm != "1":
                    problems.append(f"{os.path.basename(path)} 导入设置 textureType={tt} spriteMode={sm}（应为 8/1）")
            if problems:
                bad += 1
                print(f"!! {owner}: {guid[:8]}  " + "；".join(problems))

    print(f"\n引用 sprite: {len(seen)} 处唯一  |  有问题: {bad}")
    if not bad:
        print("全部可渲染。")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
