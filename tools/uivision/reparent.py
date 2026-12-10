"""Move a node to a new parent inside one prefab.

Rewrites the child's m_Father, drops it from the old parent's m_Children and inserts
it into the new parent's m_Children (both sides, which is what Unity requires).

Usage:
  python reparent.py PREFAB --child "a/b/c" --parent "a/b" [--index 0] [--dry-run]

Nodes are resolved like apply_rect --list: name path, plain name, unique substring or
RectTransform fileID.
"""
import argparse
import re
import sys

from apply_rect import find, layout

DOC_RE = re.compile(r"--- !u!(\d+) &(-?\d+)([^\n]*)\n(.*?)(?=\n--- !u!|\Z)", re.S)


def parse(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    docs, order = {}, []
    for m in DOC_RE.finditer(raw):
        fid = m.group(2)
        docs[fid] = [int(m.group(1)), m.group(3), m.group(4), m.start(), m.end()]
        order.append(fid)
    return raw, docs, order


def children_span(body):
    """(start, end) of the m_Children block body, or None."""
    m = re.search(r"^( *m_Children:\n)((?: *- \{fileID: -?\d+\}\n)*)", body, re.M)
    if not m:
        return None
    return m.start(2), m.end(2), m.group(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--child", required=True)
    ap.add_argument("--parent", required=True)
    ap.add_argument("--index", type=int, default=None,
                    help="position among the new parent's children (default: append)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    docs, gos, trs, rows, root = layout(args.prefab, 3096, 1204)
    raw, rdocs, order = parse(args.prefab)

    kids = find(rows, args.child)
    if len(kids) != 1:
        print(f"!! --child {args.child!r} matched {len(kids)} nodes: {kids}")
        return 1
    parents = find(rows, args.parent)
    if len(parents) != 1:
        print(f"!! --parent {args.parent!r} matched {len(parents)} nodes: {parents}")
        return 1
    child, parent = kids[0], parents[0]
    if child == parent:
        print("!! child and parent are the same node")
        return 1
    old = rows[child]["parent"]
    if old is None:
        print("!! child has no parent")
        return 1

    # walk up from the new parent: refuse cycles
    cur = parent
    while cur is not None:
        if cur == child:
            print("!! would create a cycle")
            return 1
        cur = rows[cur]["parent"]

    child_body = rdocs[child][2]
    new_body = re.sub(r"(m_Father: \{fileID: )(-?\d+)(\})",
                      lambda m: m.group(1) + parent + m.group(3), child_body, count=1)
    if new_body == child_body:
        print("!! could not rewrite m_Father")
        return 1
    rdocs[child][2] = new_body

    # remove from old parent
    span = children_span(rdocs[old][2])
    if span:
        start, end, head = span
        block = rdocs[old][2][start:end]
        kept = "".join(line for line in block.splitlines(True)
                       if f"fileID: {child}" not in line)
        rdocs[old][2] = rdocs[old][2][:start] + kept + rdocs[old][2][end:]

    # insert into new parent
    span = children_span(rdocs[parent][2])
    entry = f"  - {{fileID: {child}}}\n"
    if span:
        start, end, head = span
        block = rdocs[parent][2][start:end]
        lines = block.splitlines(True)
        idx = len(lines) if args.index is None else max(0, min(args.index, len(lines)))
        lines.insert(idx, entry)
        rdocs[parent][2] = rdocs[parent][2][:start] + "".join(lines) + rdocs[parent][2][end:]
    else:
        print("!! new parent has no m_Children block")
        return 1

    print(f"reparent {rows[child]['name']} ({child}): {rows[old]['name']} -> "
          f"{rows[parent]['name']} ({parent}) index={args.index}")
    if args.dry_run:
        return 0

    pieces, pos = [], 0
    for fid in order:
        cls, suffix, body, start, end = rdocs[fid]
        pieces.append(raw[pos:start])
        if not body.endswith("\n"):
            body += "\n"
        pieces.append(f"--- !u!{cls} &{fid}{suffix}\n{body}")
        pos = end
    pieces.append(raw[pos:])
    with open(args.prefab, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(pieces))
    print(f"wrote {args.prefab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
