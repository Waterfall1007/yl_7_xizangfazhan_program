# -*- coding: utf-8 -*-
"""把 人员panel 里 今日情况 模块的内容节点整体水平平移（贴图+标签+数字），表头/标题不动。"""
import io, re, sys

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
ROOT_NAME = "今日情况"
TARGETS = ["Text (Legacy) (2)", "Text (Legacy) (3)", "今日下井人数", "今日出人数"]
DX = float(sys.argv[1]) if len(sys.argv) > 1 else -13.2

t = io.open(PREFAB, encoding="utf-8").read()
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
            go[fid] = unesc(nm.group(1).strip()).strip('"')
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        ch = re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0",
                       children=[x for x in re.findall(r"fileID: (\d+)", ch.group(1) if ch else "") if x != "0"])

roots = [f for f, v in tr.items() if go.get(v["go"], "") == ROOT_NAME]
if not roots:
    sys.exit("找不到 %r" % ROOT_NAME)
root = roots[0]

# 只在根的直接子节点里找目标（以及直接子节点的直接子节点里找同名目标，避免误伤其它模块）
def direct(fid):
    return [c for c in tr[fid]["children"] if c in tr]

hits = []
for c in direct(root):
    nm = go.get(tr[c]["go"], "").strip()
    if nm in TARGETS:
        hits.append(c)
    else:
        for cc in direct(c):
            if go.get(tr[cc]["go"], "").strip() in TARGETS:
                hits.append(cc)

print("命中节点:", [(go.get(tr[h]["go"]), h) for h in hits])
changed = 0
for h in hits:
    b = docs[h][1]
    m = re.search(r"m_AnchoredPosition: \{x: (-?[\d.eE+]+), y: (-?[\d.eE+]+)\}", b)
    if not m:
        print("!! 无 anchoredPosition", h)
        continue
    x, y = float(m.group(1)), float(m.group(2))
    nb = b.replace(m.group(0), "m_AnchoredPosition: {x: %s, y: %s}" % (round(x + DX, 4), m.group(2)))
    t = t.replace(b, nb)
    docs[h][1] = nb
    changed += 1
    print("  %-18s x %.3f -> %.3f" % (go.get(tr[h]["go"]), x, x + DX))

io.open(PREFAB, "w", encoding="utf-8", newline="\n").write(t)
print("写入完成，改动节点", changed)
