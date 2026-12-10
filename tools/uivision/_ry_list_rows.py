# -*- coding: utf-8 -*-
"""按 Content 的 m_Children 顺序列出每行的名字 + 行内 Text 内容 + active。"""
import io, re, sys

PREFAB = sys.argv[1] if len(sys.argv) > 1 else r"Assets\UIPerfabs\人员panel.prefab"
CONTENT = sys.argv[2] if len(sys.argv) > 2 else "8496072417470954843"

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = (m.group(1), m.group(0))

def cls(fid):
    return docs[fid][0] if fid in docs else None

def body(fid):
    return docs[fid][1] if fid in docs else ""

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr = {}      # transform fid -> dict(go, father, children)
go = {}      # go fid -> dict(name, active, comps)
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        tr[fid] = dict(
            go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
            father=(re.search(r"m_Father: \{fileID: (\d+)\}", b) or [None, "0"])[1],
            children=re.findall(r"fileID: (\d+)", (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or ""),
        )
    elif c == "1":
        go[fid] = dict(
            name=unesc(re.search(r"m_Name: (.*)", b).group(1).strip()),
            active=re.search(r"m_IsActive: (\d)", b).group(1),
            comps=re.findall(r"fileID: (\d+)", (re.search(r"m_Component:(.*?)\n  m_Layer", b, re.S) or [None, ""])[1] or ""),
        )

texts = {}
for fid, (c, b) in docs.items():
    if c == "114" and "m_Text:" in b:
        g = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
        if g:
            texts[g.group(1)] = unesc(re.search(r"m_Text: (.*)", b).group(1).strip().strip('"'))

def walk(tfid, depth=0, out=None):
    out = out if out is not None else []
    g = tr[tfid]["go"]
    out.append((depth, go[g]["name"], texts.get(g, ""), go[g]["active"], tfid))
    for k in tr[tfid]["children"]:
        if k in tr:
            walk(k, depth + 1, out)
    return out

kids = tr[CONTENT]["children"]
print("Content 子节点 %d 个" % len(kids))
for n, k in enumerate(kids):
    if k not in tr:
        print("%2d  <missing %s>" % (n, k))
        continue
    g = tr[k]["go"]
    inner = [x for x in walk(k) if x[2]]
    print("%2d  %-14s active=%s  text=%r  arrow=%s" % (
        n, go[g]["name"], go[g]["active"], inner[0][2] if inner else "",
        any(x[1] == "ArrowButton" and x[3] == "1" for x in walk(k))))
