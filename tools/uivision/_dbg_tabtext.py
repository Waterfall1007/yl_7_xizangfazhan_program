# -*- coding: utf-8 -*-
import io, re

t = io.open(r"Assets\UIPerfabs\人员panel.prefab", encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go, tr = {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c == "1":
        nm = re.search(r"m_Name: (.*)", b)
        if nm:
            go[fid] = unesc(nm.group(1).strip())
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0")


def name_of(tfid):
    if tfid not in tr:
        return "(none)"
    return go.get(tr[tfid]["go"], "?")


for fid, (c, b) in docs.items():
    if c != "114" or "m_Text:" not in b:
        continue
    txt = unesc(re.search(r"m_Text: (.*)", b).group(1).strip()).strip('"')
    if txt not in ("井巷工程", "人员列表"):
        continue
    gid = re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1)
    tfs = [k for k, v in tr.items() if v["go"] == gid]
    if not tfs:
        print(txt, "no transform")
        continue
    tf = tfs[0]
    p1 = tr[tf]["father"]
    p2 = tr[p1]["father"] if p1 in tr else None
    p3 = tr[p2]["father"] if p2 in tr else None
    print("%-6s GO=%s  parent=%s  gp=%s  ggp=%s" % (txt, gid, name_of(p1), name_of(p2), name_of(p3)))
