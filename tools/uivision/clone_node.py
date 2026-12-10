"""Clone an existing node (GameObject + components + RectTransform) as a child of another.

Hand-writing new prefab nodes means copying component GUIDs by hand, which the
project's hard rule forbids. Cloning an existing node sidesteps that: the copy reuses
components that already import cleanly, and only the fileIDs, name, parent and rect
change.

After cloning, four things are easy to get wrong (see HANDOFF rule 4) and this script
handles all of them: m_IsActive (copied as-is, override with --inactive),
m_Children (emptied), m_Component (rewritten to the new ids), m_Father (the target).

Usage:
  python clone_node.py PREFAB --template "指南针 (1)/Image" --parent "Left/bg/全矿三级矿量" \
      --name 框体 --index 0
  python clone_node.py PREFAB --template ... --parent ... --name 图标 --dry-run
"""
import argparse
import random
import re
import sys

from apply_rect import find, layout

BLOCK = re.compile(r"--- !u!(\d+) &(\d+)\n")
NEW_ID = re.compile(r"fileID: -?\d+")


def doc_blocks(raw):
    """[(class, fid, start, end, text)] in file order."""
    marks = [(m.start(), m.group(1), m.group(2)) for m in BLOCK.finditer(raw)]
    out = []
    for i, (pos, cls, fid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(raw)
        out.append((cls, fid, pos, end, raw[pos:end]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--template", required=True)
    ap.add_argument("--parent", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--index", type=int, default=None, help="child index (0 = first/behind)")
    ap.add_argument("--inactive", action="store_true")
    ap.add_argument("--raycast", default=None, help="0/1 -> rewrite m_RaycastTarget on the cloned Image")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    tpl_hits, par_hits = find(rows, a.template), find(rows, a.parent)
    if len(tpl_hits) != 1:
        print(f"!! template {a.template!r}: {len(tpl_hits)} matches")
        return 1
    if len(par_hits) != 1:
        print(f"!! parent {a.parent!r}: {len(par_hits)} matches")
        return 1
    tpl, par = tpl_hits[0], par_hits[0]

    raw = open(a.prefab, encoding="utf-8", errors="replace").read()
    blocks = doc_blocks(raw)
    byid = {fid: (cls, start, end, text) for cls, fid, start, end, text in blocks}

    # template: GameObject + every component listed on it (the transform included)
    go = trs[tpl]["go"]
    go_cls, go_start, go_end, go_text = byid[go]
    comp_ids = re.findall(r"component: \{fileID: (-?\d+)\}", go_text)
    if str(tpl) not in comp_ids:
        print(f"!! template transform {tpl} not listed on its GameObject")
        return 1
    tpl_ids = [str(go)] + comp_ids
    for i in tpl_ids:
        if i not in byid:
            print(f"!! template component {i} block missing")
            return 1

    # fresh ids, unique against the whole file
    used = set(byid)
    new_id = {}
    # Unity stores fileIDs as signed 64-bit: anything above 2^63-1 makes Unity reject
    # the whole prefab ("no GameObjects in the file"), so keep the range safe.
    ID_MIN, ID_MAX = 10 ** 17, 2 ** 63 - 2
    for i in tpl_ids:
        while True:
            cand = str(random.randint(ID_MIN, ID_MAX))
            if cand not in used:
                used.add(cand)
                new_id[i] = cand
                break

    print(f"~ template {a.template!r} -> new node {a.name!r} under {a.parent!r}")
    for old, new in new_id.items():
        print(f"    {old} -> {new}")

    # rewrite template blocks
    out_blocks = []
    for i in tpl_ids:
        cls, start, end, text = byid[i]
        body = text
        body = re.sub(r"^--- !u!(\d+) &-?\d+", rf"--- !u!\1 &{new_id[i]}", body, count=1, flags=re.M)
        for old, new in new_id.items():
            body = body.replace(f"fileID: {old}", f"fileID: {new}")
        if i == str(tpl):
            body = re.sub(r"^  m_Father: \{fileID: -?\d+\}", f"  m_Father: {{fileID: {par}}}", body, count=1, flags=re.M)
            body = re.sub(r"^  m_RootOrder: \d+", f"  m_RootOrder: {a.index or 0}", body, count=1, flags=re.M)
            body = re.sub(r"(^  m_Children:\n)(?:  - \{fileID: -?\d+\}\n)+", r"\1", body, count=1, flags=re.M)
            if not re.search(r"^  m_Children: \[\]", body, re.M):
                body = re.sub(r"(^  m_Children:\n)(?!  - )", r"\1  m_Children: []\n", body, count=1, flags=re.M)
                body = re.sub(r"^  m_Children:\n  m_Children: \[\]\n", "  m_Children: []\n", body, count=1, flags=re.M)
        if a.raycast is not None and "m_RaycastTarget" in body:
            body = re.sub(r"^  m_RaycastTarget: \d", f"  m_RaycastTarget: {a.raycast}", body, count=1, flags=re.M)
        if i == str(go):
            body = re.sub(r"^  m_Name: .*$", f"  m_Name: {a.name}", body, count=1, flags=re.M)
            body = re.sub(r"^  m_IsActive: \d", f"  m_IsActive: {'0' if a.inactive else '1'}", body, count=1, flags=re.M)
        out_blocks.append((cls, new_id[i], body))

    # parent's m_Children: insert the new transform
    pcls, pstart, pend, ptext = byid[par]
    new_ptext = ptext
    m = re.search(r"^  m_Children: (\[\])\n", ptext, re.M)
    if m:
        new_ptext = ptext[:m.start()] + f"  m_Children:\n  - {{fileID: {new_id[str(tpl)]}}}\n" + ptext[m.end():]
    else:
        cm = re.search(r"^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)+)", ptext, re.M)
        if not cm:
            print("!! parent m_Children not recognised")
            return 1
        entries = re.findall(r"  - \{fileID: -?\d+\}\n", cm.group(1))
        idx = a.index if a.index is not None else len(entries)
        entries.insert(idx, f"  - {{fileID: {new_id[str(tpl)]}}}\n")
        new_ptext = ptext[:cm.start()] + "  m_Children:\n" + "".join(entries) + ptext[cm.end():]

    if a.dry_run:
        print(f"    parent children count before: "
              f"{len(re.findall(r'  - .fileID', ptext))} after: {len(re.findall(r'  - .fileID', new_ptext))}")
        print("(dry run, nothing written)")
        return 0

    raw = raw[:pstart] + new_ptext + raw[pend:]
    # append the cloned blocks at the end of the file
    if not raw.endswith("\n"):
        raw += "\n"
    for cls, fid, body in out_blocks:
        if not body.endswith("\n"):
            body += "\n"
        raw += body
    open(a.prefab, "w", encoding="utf-8", newline="").write(raw)
    print(f"wrote {a.prefab} (+{len(out_blocks)} docs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
