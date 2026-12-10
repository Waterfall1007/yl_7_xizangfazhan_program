"""Fix texture .meta files that are not imported as Sprites, keeping their GUIDs.

Why this exists: an Image references a sprite as {fileID: 21300000, guid: ...}.
If the texture's .meta says textureType: 0 (Default), no sprite sub-asset exists at
that fileID, so Unity draws a white box. Re-exporting art through some tools writes
such a .meta, and `gen_meta.py --only-missing` skips it because the file exists --
checking content rather than existence is the point of this script.

The GUID is preserved, so every existing scene/prefab reference stays valid.

Usage:
  python fix_sprite_metas.py [--dir Assets/UI/首页_slices] [--apply]
"""
import argparse
import glob
import os
import re
import sys

TEMPLATE_CANDIDATES = [
    "Assets/UI/首页_slices/HeaderButton_left.png.meta",
    "Assets/UI/安全运行bg.png.meta",
]


def find_template() -> str:
    for c in TEMPLATE_CANDIDATES:
        if os.path.exists(c):
            t = open(c, encoding="utf-8", errors="replace").read()
            if "textureType: 8" in t and "spriteMode: 1" in t:
                return c
    # 退而求其次：项目里任意一个 Sprite meta
    for m in glob.glob("Assets/**/*.png.meta", recursive=True):
        t = open(m, encoding="utf-8", errors="replace").read()
        if "textureType: 8" in t and "spriteMode: 1" in t:
            return m
    raise SystemExit("找不到可用的 Sprite meta 模板")


def stable_guid(path: str) -> str:
    """Deterministic 32-hex GUID from the file name, so re-runs keep the same reference."""
    import hashlib
    return hashlib.sha256(os.path.basename(path).encode("utf-8")).hexdigest()[:32]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="Assets/UI/首页_slices")
    ap.add_argument("--apply", action="store_true", help="真正写入；不加只报告")
    ap.add_argument("--max-size", type=int, default=8192)
    ap.add_argument("--create-missing", action="store_true",
                    help="给同目录下还没有 .meta 的 PNG 新建 Sprite meta（guid 由文件名决定）")
    a = ap.parse_args()

    tmpl_path = find_template()
    tmpl = open(tmpl_path, encoding="utf-8").read()
    print(f"模板: {tmpl_path}")

    created = 0
    if a.create_missing:
        for png in sorted(glob.glob(os.path.join(a.dir, "*.png"))):
            meta = png + ".meta"
            if os.path.exists(meta):
                continue
            guid = stable_guid(png)
            new = tmpl
            new = re.sub(r"^guid: \w+$", f"guid: {guid}", new, count=1, flags=re.M)
            new = re.sub(r"^(\s*spriteID: )\w+$", rf"\g<1>{guid}", new, count=1, flags=re.M)
            new = re.sub(r"maxTextureSize: \d+", f"maxTextureSize: {a.max_size}", new)
            print(f"  {'新建' if a.apply else '待新建'} {os.path.basename(png)}: guid={guid}")
            if a.apply:
                open(meta, "w", encoding="utf-8", newline="\n").write(new)
            created += 1

    fixed = ok = 0
    for meta in sorted(glob.glob(os.path.join(a.dir, "*.png.meta"))):
        body = open(meta, encoding="utf-8", errors="replace").read()
        tt = re.search(r"^  textureType: (\d+)", body, re.M)
        sm = re.search(r"^  spriteMode: (\d+)", body, re.M)
        g = re.search(r"^guid: (\w+)$", body, re.M)
        name = os.path.basename(meta)[:-9]
        if tt and tt.group(1) == "8" and sm and sm.group(1) == "1":
            ok += 1
            continue
        if not g:
            print(f"  跳过 {name}: 没有 guid")
            continue
        guid = g.group(1)
        new = tmpl
        new = re.sub(r"^guid: \w+$", f"guid: {guid}", new, count=1, flags=re.M)
        new = re.sub(r"^(\s*spriteID: )\w+$", rf"\g<1>{guid}", new, count=1, flags=re.M)
        new = re.sub(r"maxTextureSize: \d+", f"maxTextureSize: {a.max_size}", new)
        print(f"  {'修复' if a.apply else '待修复'} {name}: textureType={tt.group(1) if tt else '?'} "
              f"spriteMode={sm.group(1) if sm else '?'} -> 8/1  (guid 保留 {guid[:12]}…)")
        if a.apply:
            open(meta, "w", encoding="utf-8", newline="\n").write(new)
        fixed += 1

    print(f"\n已正确: {ok}    {'已修复' if a.apply else '需修复'}: {fixed}"
          + (f"    新建 meta: {created}" if a.create_missing else "")
          + ("" if a.apply else "   （加 --apply 才写入）"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
