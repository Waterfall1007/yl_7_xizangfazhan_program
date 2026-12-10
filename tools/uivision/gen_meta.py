"""Give freshly exported PNGs a Unity sprite .meta, using an existing project meta as template.

Why: without .meta there is no GUID, and a prefab/scene cannot reference the sprite.
Unity generates .meta on import, but that requires opening the editor; this does it
offline with the project's own importer settings so the format always matches the
Unity version in use.

Also renames Figma's auto-generated names (Group 1321xxxx.png) to semantic ones.
"""
import argparse
import hashlib
import os
import shutil
import sys

DEFAULT_TEMPLATE = r"Assets/UI/安全运行bg.png.meta"
DEFAULT_DIR = r"Assets/UI/首页_slices"

# Figma 自动命名 -> 语义名。左边是「宽度x高度」, 用于校验没认错图。
RENAME = {
    (6192, 314): "顶栏_背景@2x",
    (3076, 31): "顶栏_装饰线",
    (232, 31): "顶栏_待确认_232x31",
    (198, 41): None,   # 4 张，按主色分：蓝=默认 黄=选中
    (141, 41): None,
}


def stable_guid(path: str) -> str:
    """Deterministic 32-hex GUID from the file name, so re-runs keep the same reference."""
    h = hashlib.sha256(os.path.basename(path).encode("utf-8")).hexdigest()
    return h[:32]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=DEFAULT_DIR)
    ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    ap.add_argument("--max-size", type=int, default=8192)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-rename", action="store_true",
                    help="keep the Figma file names (the sandbox denies renaming existing files); "
                         "only write .meta and record the semantic mapping")
    ap.add_argument("--only-missing", action="store_true",
                    help="skip PNGs that already have a .meta, so existing sprite GUIDs stay untouched")
    a = ap.parse_args()

    if not os.path.exists(a.template):
        print(f"template not found: {a.template}")
        return 1
    template = open(a.template, encoding="utf-8").read()

    from PIL import Image
    import numpy as np

    plan = []
    files = sorted(f for f in os.listdir(a.dir) if f.lower().endswith(".png"))
    skipped = 0
    for f in files:
        p = os.path.join(a.dir, f)
        if a.only_missing and os.path.exists(p + ".meta"):
            skipped += 1
            continue
        with Image.open(p) as im:
            w, h = im.size
            a_ = np.asarray(im.convert("RGBA"))[..., 3]
            ys, xs = np.nonzero(a_ > 8)
            px = np.asarray(im.convert("RGB"))[ys, xs].astype(int) if len(xs) else None
        # 主色：亮蓝 vs 金黄
        tone = ""
        if (w, h) in ((198, 41), (141, 41)) and px is not None:
            r, g, b = px.mean(axis=0)
            tone = "_选中" if (r > b * 0.8 and r > 120) else "_默认"
            size_tag = "宽" if w == 198 else "窄"
            new = f"tab_{size_tag}{tone}"
        else:
            new = RENAME.get((w, h)) or f"待确认_{w}x{h}"
        plan.append((p, w, h, new + ".png", tone))

    # 同名去重：加 _2 _3
    seen = {}
    final = []
    for p, w, h, name, tone in plan:
        base, ext = os.path.splitext(name)
        if name in seen:
            seen[name] += 1
            name = f"{base}_{seen[name]}{ext}"
        else:
            seen[name] = 1
        final.append((p, w, h, name))

    mapping = []

    for p, w, h, name in final:
        dst = os.path.join(a.dir, name)
        if os.path.abspath(p) != os.path.abspath(dst):
            if a.no_rename:
                # 保留原名，只把语义名记录到映射表
                dst = p
            else:
                if not a.dry_run:
                    shutil.move(p, dst)
                print(f"rename  {os.path.basename(p):28s} -> {name}")
        meta = dst + ".meta"
        g = stable_guid(dst)
        body = template
        body = __import__("re").sub(r"^guid: \w+$", f"guid: {g}", body, count=1, flags=__import__("re").M)
        body = __import__("re").sub(r"maxTextureSize: \d+", f"maxTextureSize: {a.max_size}", body)
        body = __import__("re").sub(r"^\s*maxTextureSizeSet: \d+$", "  maxTextureSizeSet: 1", body, flags=__import__("re").M)
        if not a.dry_run:
            open(meta, "w", encoding="utf-8", newline="\n").write(body)
        print(f"meta    {name:28s} guid={g}  maxSize={a.max_size}  ({w}x{h})")
        mapping.append((os.path.basename(dst), name, g, w, h))

    if mapping and not a.dry_run:
        import json
        with open(os.path.join(a.dir, "_切图映射.json"), "w", encoding="utf-8") as f:
            json.dump([{"file": m[0], "role": m[1], "guid": m[2], "w": m[3], "h": m[4]}
                       for m in mapping], f, ensure_ascii=False, indent=1)

    print(f"\n{len(final)} files processed{' (dry run)' if a.dry_run else ''}"
          + (f", {skipped} skipped (already had .meta)" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
