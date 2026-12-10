# -*- coding: utf-8 -*-
"""人员定位：tab 底图归属 + 旧表头隐藏 + 静态行停用（一次改完）。"""
import io, re, sys

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
LEFT_TAB = "536863db914b7db1e041b43386e7bb4c"   # 左半亮（井巷工程选中）
RIGHT_TAB = "99789c8605e7382e8a9cc75c5d53e26c"  # 右半亮（人员列表选中）

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr, go = {}, {}
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        tr[fid] = dict(go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
                       father=(re.search(r"m_Father: \{fileID: (\d+)\}", b) or [None, "0"])[1],
                       children=re.findall(r"fileID: (\d+)", (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or ""))
    elif c == "1":
        go[fid] = dict(name=unesc(re.search(r"m_Name: (.*)", b).group(1).strip()),
                       active=re.search(r"m_IsActive: (\d)", b).group(1))

def by_name(n, father=None):
    for fid, d in tr.items():
        if n in go[d["go"]]["name"] and (father is None or d["father"] == father):
            return fid
    return None

def comps(tfid):
    b = docs[tr[tfid]["go"]][1]
    return re.findall(r"fileID: (\d+)", (re.search(r"m_Component:(.*?)\n  m_Layer", b, re.S) or [None, ""])[1] or "")

def set_active(tfid, v):
    g = tr[tfid]["go"]
    b = docs[g][1]
    nb = re.sub(r"^  m_IsActive: \d", "  m_IsActive: %d" % v, b, count=1, flags=re.M)
    docs[g][1] = nb
    return nb != b

def set_sprite(tfid, guid):
    for c in comps(tfid):
        if c not in docs or "m_Sprite:" not in docs[c][1]:
            continue
        b = docs[c][1]
        nb = re.sub(r"m_Sprite: \{fileID: -?\d+, guid: [0-9a-f]+, type: \d+\}",
                    "m_Sprite: {fileID: 21300000, guid: %s, type: 3}" % guid, b, count=1)
        docs[c][1] = nb
        return nb != b
    return False

def set_rect(tfid, x, y, w, h):
    b = docs[tfid][1]
    nb = b
    for key, val in (("m_AnchoredPosition", "x: %.4f, y: %.4f" % (x, y)),
                     ("m_SizeDelta", "x: %.4f, y: %.4f" % (w, h))):
        nb = re.sub(r"  %s: \{x: [-0-9.e]+, y: [-0-9.e]+\}" % key, "  %s: {%s}" % (key, val), nb, count=1)
    docs[tfid][1] = nb

left = by_name("Left")
bg = by_name("bg", left)
jing = by_name("井巷List", bg)
ren = by_name("人员List", bg)
tab_shared = by_name("tab条", bg)

print("井巷List RT", jing, "人员List RT", ren, "共享tab条 RT", tab_shared)
print("井巷List 子节点", [go[tr[k]['go']]['name'] for k in tr[jing]['children'] if k in tr])
print("人员List 子节点", [go[tr[k]['go']]['name'] for k in tr[ren]['children'] if k in tr])

# 1) 共享 tab 条停用
print("共享tab条 停用:", set_active(tab_shared, 0))
# 2) 人员List 的 tab 条换成右亮 + 归位
tab_ren = by_name("tab条", ren)
print("人员List/tab条 sprite->右亮:", set_sprite(tab_ren, RIGHT_TAB))
set_rect(tab_ren, 8.3, 265.23, 408, 47)
# 3) 旧表头隐藏
for lst, label in ((jing, "井巷List"), (ren, "人员List")):
    hdr = by_name("Image", lst)
    if hdr:
        print("%s 旧表头停用:" % label, set_active(hdr, 0))
        for k in tr[hdr]["children"]:
            if k in tr:
                set_active(k, 0)
    else:
        print("%s 没有旧表头 Image" % label)

out = "".join("--- !u!" + c + " &" + fid + b[b.index("\n"):] if False else docs[fid][1] for fid in docs)
io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
print("wrote", PREFAB)
