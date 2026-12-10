"""Remove orphan `- {fileID: ...}` entries that follow an empty `m_Children: []`.

Why: when cloning a transform that already has children, a naive "replace the
children list with []" leaves the original list items dangling under an empty list.
Unity refuses such a prefab/scene. This repairs that exact shape and nothing else.

Usage:
  python fix_orphan_children.py FILE [--apply]
"""
import argparse
import re
import sys

CHILD = re.compile(r"^\s+- \{fileID: -?\d+\}\s*$")
EMPTY = re.compile(r"^\s+m_Children: \[\]\s*$")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    lines = open(a.path, encoding="utf-8").read().split("\n")
    out, i, removed, sites = [], 0, 0, 0
    while i < len(lines):
        out.append(lines[i])
        if EMPTY.match(lines[i]):
            j = i + 1
            while j < len(lines) and CHILD.match(lines[j]):
                j += 1
            if j > i + 1:
                removed += j - (i + 1)
                sites += 1
                i = j
                continue
        i += 1

    print(f"{a.path}: 发现 {sites} 处 / {removed} 行残影子节点")
    if a.apply and removed:
        open(a.path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
        print("  已清除")
    elif removed:
        print("  （加 --apply 才写入）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
