# -*- coding: utf-8 -*-
"""人员定位：把井巷List 行模板的内层位置对齐设计（Content padding=0 → 根行几何）。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]
order = list(docs)

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr, go = {}, {}
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        tr[fid] = dict(go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
                       father=(re.search(r"m_Father: \{fileID: (\d+)\}", b) or [None, "0"])[1],
                       children=re.findall(r"fileID: (\d+)", (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or ""))
    elif c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())

def child(fid, name):
    for k in tr[fid]["children"]:
        if k in tr and name in go[tr[k]["go"]]:
            return k
    return None

def first(name):
    for fid in tr:
        if name in go[tr[fid]["go"]]:
            return fid
    return None

def set_rect(tfid, x, y, w=None, h=None):
    b = docs[tfid][1]
    b = re.sub(r"  m_AnchoredPosition: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
               "  m_AnchoredPosition: {x: %.4f, y: %.4f}" % (x, y), b, count=1)
    if w is not None:
        b = re.sub(r"  m_SizeDelta: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
                   "  m_SizeDelta: {x: %.4f, y: %.4f}" % (w, h), b, count=1)
    docs[tfid][1] = b

jing = child(child(first("Left"), "bg"), "井巷List")
tpl = child(child(jing, "DeviceList"), "RYItem")
cp = child(tpl, "ContentPanel")
ab = child(cp, "ArrowButton")
tg = child(cp, "Toggle")
tx = child(cp, "Text")
chev = child(ab, "chevron")
print("tpl", tpl, "cp", cp, "ab", ab, "toggle", tg, "text", tx, "chev", chev)

# Content 左沿 30.2、宽 410.3 → ContentPanel 中心 x = 235.2
set_rect(tpl, 198.15, 105.95, 410, 32)
set_rect(cp, 205, -16, 410, 32)
set_rect(tg, 61.5 + 9.55 - 235.2, 0.5, 19.1, 19.1)      # 复选框左沿 61.5
set_rect(tx, 118.5 + 150 - 235.2, 0, 300, 30)            # 文字左沿 118.5
set_rect(ab, -132.7, 4.25, 55.3, 32)
if chev:
    set_rect(chev, 93.0 + 10 - 102.5, -0.2, 20, 10)      # 三角左沿 93（ArrowButton 中心 102.5）

out = "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" + "".join(docs[f][1] for f in order)
io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
print("wrote", PREFAB)
