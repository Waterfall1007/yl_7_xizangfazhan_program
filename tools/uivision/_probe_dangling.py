"""一次性排查：列出 m_GameObject / m_Component / m_Father / m_Children 悬空引用，
并做父子双向一致性检查。用法：python _probe_dangling.py <prefab>"""
import re, sys
from prefab_tree import parse, build

P = sys.argv[1]
raw = open(P, encoding="utf-8", errors="replace").read()
docs, order = parse(P)
gos, trs = build(docs)
known = set(docs)


def path(fid, limit=14):
    out, cur, g = [], fid, 0
    while cur and cur != "0" and g < limit:
        t = trs.get(cur)
        if not t:
            out.append("?")
            break
        out.append(gos.get(t["go"], {}).get("name", "?"))
        cur = t["father"]
        g += 1
    return "/".join(reversed(out))


print("=== A. 组件的 m_GameObject 悬空 ===")
n = 0
for fid, (cls, body) in docs.items():
    if cls in ("1", "4", "224"):
        continue
    m = re.search(r"^  m_GameObject: \{fileID: (-?\d+)\}", body, re.M)
    if m and m.group(1) not in known:
        n += 1
        head = body.strip().splitlines()[0][:70] if body.strip() else ""
        print(f"  !! {fid} (class {cls}) -> GO {m.group(1)}  {head}")
print(f"  共 {n} 处")

print("=== B. GameObject 的 m_Component 悬空 / Transform 缺失 ===")
n = 0
for fid, (cls, body) in docs.items():
    if cls != "1":
        continue
    for ref in re.findall(r"component: \{fileID: (-?\d+)\}", body):
        if ref not in known:
            n += 1
            print(f"  !! GO {fid} 的组件 {ref} 不存在")
print(f"  共 {n} 处")

print("=== C. 父子双向一致性 ===")
n = 0
for fid, tt in trs.items():
    f = tt["father"]
    if not f or f == "0":
        continue
    if f not in trs:
        n += 1
        print(f"  !! {fid} 的父 {f} 不存在  路径={path(fid)}")
        continue
    if fid not in trs[f]["children"]:
        n += 1
        print(f"  !! {fid} ({gos.get(tt['go'], {}).get('name')}) 不在父 {f} 的 children 里  路径={path(fid)}")
for fid, tt in trs.items():
    for ch in tt["children"]:
        if ch not in trs:
            n += 1
            print(f"  !! {fid} 的 children 里 {ch} 不存在  路径={path(fid)}")
        elif trs[ch]["father"] != fid:
            n += 1
            print(f"  !! {fid} 的 children 里 {ch} 的 father={trs[ch]['father']} 路径={path(fid)}")
print(f"  共 {n} 处")

print("=== D. GO 缺少 Transform ===")
n = 0
for fid, (cls, body) in docs.items():
    if cls != "1":
        continue
    comps = re.findall(r"component: \{fileID: (-?\d+)\}", body)
    if not any(docs.get(c, ("", ""))[0] in ("4", "224") for c in comps if c in docs):
        n += 1
        print(f"  !! GO {fid} 没有 Transform/RectTransform")
print(f"  共 {n} 处")
