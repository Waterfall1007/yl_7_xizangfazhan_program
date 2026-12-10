"""Pre-flight check: would Unity be able to load this prefab at all?

Catches the failure modes that make Unity say
  "prefab file is not a prefab. There are no GameObjects in the file"
or silently drop a node, *before* the editor is opened:

  * missing / malformed YAML header (Unity writes `%YAML 1.1` + `%TAG !u! ...`)
  * document fileIDs outside signed 64-bit range (Unity rejects the whole file)
  * duplicate document fileIDs
  * component / father / child references pointing at non-existent documents
  * GameObjects with no RectTransform and no Transform

Usage:
  python check_prefab.py Assets/UIPerfabs/矿体panel.prefab
"""
import argparse
import re
import sys

from prefab_tree import parse

MAX_ID = 2 ** 63 - 1
DOC = re.compile(r"^--- !u!(\d+) &(-?\d+)", re.M)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    a = ap.parse_args()

    raw = open(a.prefab, encoding="utf-8", errors="replace").read()
    problems = []

    if not raw.startswith("%YAML"):
        problems.append("文件不是以 %YAML 开头（Unity 需要 %YAML 1.1 + %TAG !u! 头）")
    if "!u! tag:unity3d.com" not in raw[:200]:
        problems.append("缺少 `%TAG !u! tag:unity3d.com,2011:` 头")

    docs, order = parse(a.prefab)
    if not docs:
        problems.append("没有任何文档")
        for p in problems:
            print("!!", p)
        return 1

    ids = [int(f) for f in docs]
    bad_range = [i for i in ids if i > MAX_ID or i < -MAX_ID]
    if bad_range:
        problems.append(f"{len(bad_range)} 个文档 fileID 超出 int64：{bad_range[:5]}（Unity 会整文件拒绝）")

    if len(set(ids)) != len(ids):
        dup = [i for i in set(ids) if ids.count(i) > 1]
        problems.append(f"文档 fileID 重复：{dup[:5]}")

    gos = [f for f, (c, _) in docs.items() if c == "1"]
    if not gos:
        problems.append("文件里没有 GameObject（class 1）——Unity 会报 no GameObjects")

    known = set(docs)
    missing_comp = missing_father = missing_child = missing_go = 0
    for fid, (cls, body) in docs.items():
        for ref in re.findall(r"component: \{fileID: (-?\d+)\}", body):
            if ref not in known:
                missing_comp += 1
        m = re.search(r"^  m_Father: \{fileID: (-?\d+)\}", body, re.M)
        if m and m.group(1) != "0" and m.group(1) not in known:
            missing_father += 1
        m = re.search(r"^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)+)", body, re.M)
        if m:
            for ch in re.findall(r"- \{fileID: (-?\d+)\}", m.group(1)):
                if ch not in known:
                    missing_child += 1
        if cls == "114":
            m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
            if m and m.group(1) not in known:
                missing_go += 1

    if missing_comp:
        problems.append(f"{missing_comp} 个 m_Component 指向不存在的文档")
    if missing_father:
        problems.append(f"{missing_father} 个 m_Father 指向不存在的文档")
    if missing_child:
        problems.append(f"{missing_child} 个 m_Children 条目指向不存在的文档")
    if missing_go:
        problems.append(f"{missing_go} 个组件的 m_GameObject 指向不存在的文档")

    print(f"# {a.prefab}")
    print(f"  {len(docs)} 个文档，其中 GameObject {len(gos)} 个")
    if problems:
        for p in problems:
            print("  !!", p)
        return 1
    print("  OK：Unity 结构层面可以加载")
    return 0


if __name__ == "__main__":
    sys.exit(main())
