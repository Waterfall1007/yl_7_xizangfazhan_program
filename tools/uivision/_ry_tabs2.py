# -*- coding: utf-8 -*-
"""列出 人员panel 里所有 tab 相关节点（井巷工程/人员列表/设备列表）及其父链。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr, go, comps = {}, {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c in ("224", "4"):
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0",
                       children=[x for x in re.findall(r"fileID: (\d+)",
                                 (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or "") if x != "0"])
    elif c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())
    elif gm:
        comps.setdefault(gm.group(1), []).append((c, fid, b))

def path(tfid):
    out = []
    cur = tfid
    for _ in range(12):
        if cur not in tr: break
        out.append(go.get(tr[cur]["go"], "?"))
        cur = tr[cur]["father"]
    return "/".join(reversed(out))

targets = [k for k, v in go.items() if v.strip('"') in ("井巷工程", "人员列表", "设备列表")]
for g in targets:
    tf = [f for f in tr if tr[f]["go"] == g]
    if not tf: continue
    tfid = tf[0]
    print("\nGO %s  name=%r" % (g, go[g]))
    print("   path:", path(tfid))
    for c, fid, b in comps.get(g, []):
        tag = {"114": "Image/Text/Other", "222": "CanvasRenderer"}.get(c, c)
        extra = ""
        if "m_Color:" in b:
            extra += " color=" + " ".join(b.split("m_Color:")[1].split("}")[0].split())
        if "m_Script:" in b:
            extra += " script=" + (re.search(r"guid: (\w+)", b).group(1) if re.search(r"guid: (\w+)", b) else "?")
        if "m_Text:" in b:
            extra += " text=" + unesc(re.search(r"m_Text: (.*)", b).group(1).strip())
        print("   comp %s %s %s" % (c, fid, extra))
