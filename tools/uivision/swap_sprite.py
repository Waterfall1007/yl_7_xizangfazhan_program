"""Point an Image component at a different sprite, by node path.

Guarded by the project's hard rule: a sprite reference is
`m_Sprite: {fileID: 21300000, guid: ..., type: 3}`. Writing any other fileID renders
white — and the trailing `, type: 3` is part of the rule: without it Unity cannot
resolve the sprite sub-asset and the Image draws as a solid white block.

Usage:
  python swap_sprite.py PREFAB --node "三率指标/Image (1)" --guid c8c0173f67873fa4ea013d07ec96303f
"""
import argparse
import json
import os
import re
import sys

from apply_rect import block_end, find, layout


def guidmap(cache="tools/uivision/out/_guidmap.json"):
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    return {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--node", action="append", required=True)
    ap.add_argument("--guid", default=None, help="new sprite guid (omit to only set properties)")
    ap.add_argument("--raycast", default=None, help="0/1 -> m_RaycastTarget")
    ap.add_argument("--preserve-aspect", default=None, help="0/1 -> m_PreserveAspect")
    ap.add_argument("--color", default=None, help="RRGGBB -> m_Color（Image 是染色的，不是白色）")
    ap.add_argument("--alpha", default=None,
                    help="0..1 -> 只改 m_Color 的 alpha（0 保留点击区域但看不见，比禁用组件安全）")
    ap.add_argument("--clear-sprite", action="store_true",
                    help="把 m_Sprite 置为 fileID 0：无贴图的 Image 会渲染成纯色块")
    ap.add_argument("--enabled", default=None,
                    help="0/1 -> m_Enabled：0 关掉该 Image 组件本身（GameObject 和文字还在）")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not (a.guid or a.raycast is not None or a.preserve_aspect is not None
            or a.color or a.clear_sprite or a.enabled is not None or a.alpha is not None):
        print("nothing to do: give --guid / --raycast / --preserve-aspect / --color / --clear-sprite / --enabled / --alpha")
        return 1

    for node in a.node:
        pass
    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    raw = open(a.prefab, encoding="utf-8", errors="replace").read()

    for spec in a.node:
        hits = find(rows, spec)
        if len(hits) != 1:
            print(f"!! {spec!r}: {len(hits)} matches")
            return 1
        fid = hits[0]
        go = trs[fid]["go"]
        comp = None
        for did, (cls, body) in docs.items():
            if cls != "114" or "m_Sprite:" not in body:
                continue
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if m and m.group(1) == go:
                comp = did
                break
        if comp is None:
            print(f"!! {spec}: no Image component")
            return 1
        start = raw.index(f"--- !u!114 &{comp}")
        end = block_end(raw, start)
        block = raw[start:end]
        new = block
        if a.guid:
            old = re.search(r"m_Sprite: \{fileID: \d+(?:, guid: (\w+))?", block)
            new, n = re.subn(r"m_Sprite: \{fileID: \d+(?:, guid: \w+)?(?:, type: \d+)?\}",
                             f"m_Sprite: {{fileID: 21300000, guid: {a.guid}, type: 3}}",
                             new, count=1)
            if n == 0:
                print(f"!! {spec}: no m_Sprite replaced")
                return 1
            was = old.group(1)[:8] if (old and old.group(1)) else "none"
            print(f"~ {spec}: sprite {was} -> {a.guid[:8]}")
        if a.raycast is not None:
            new = re.sub(r"^  m_RaycastTarget: \d", f"  m_RaycastTarget: {a.raycast}", new, count=1, flags=re.M)
            print(f"~ {spec}: raycastTarget -> {a.raycast}")
        if a.preserve_aspect is not None:
            new = re.sub(r"^  m_PreserveAspect: \d", f"  m_PreserveAspect: {a.preserve_aspect}", new, count=1, flags=re.M)
            print(f"~ {spec}: preserveAspect -> {a.preserve_aspect}")
        if a.enabled is not None:
            new, n = re.subn(r"^  m_Enabled: \d", f"  m_Enabled: {a.enabled}", new, count=1, flags=re.M)
            print(f"~ {spec}: 组件 m_Enabled -> {a.enabled} ({n})")
        if a.clear_sprite:
            new = re.sub(r"m_Sprite: \{fileID: \d+(?:, guid: \w+)?(?:, type: \d+)?\}",
                         "m_Sprite: {fileID: 0}", new, count=1)
            print(f"~ {spec}: sprite -> 无贴图（纯色块）")
        if a.color:
            h = a.color.lstrip("#")
            r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
            new, n = re.subn(r"^  m_Color: \{r: [\d.]+, g: [\d.]+, b: [\d.]+, a: [\d.]+\}",
                             f"  m_Color: {{r: {r:.6f}, g: {g:.6f}, b: {b:.6f}, a: 1}}",
                             new, count=1, flags=re.M)
            print(f"~ {spec}: colour -> #{h.upper()} ({n})")
        if a.alpha is not None:
            def _setalpha(m):
                return (f"  m_Color: {{r: {m.group(1)}, g: {m.group(2)}, "
                        f"b: {m.group(3)}, a: {float(a.alpha):.6f}}}")
            new, n = re.subn(
                r"^  m_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: [\d.]+\}", _setalpha,
                new, count=1, flags=re.M)
            print(f"~ {spec}: alpha -> {a.alpha} ({n})")
        raw = raw[:start] + new + raw[end:]

    if a.dry_run:
        print("(dry run)")
        return 0
    open(a.prefab, "w", encoding="utf-8", newline="").write(raw)
    print(f"wrote {a.prefab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
