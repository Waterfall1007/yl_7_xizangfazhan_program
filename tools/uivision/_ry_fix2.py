# -*- coding: utf-8 -*-
"""人员定位：tab 底图归位/归属、旧表头隐藏、静态行停用、行模板对齐设计。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
LEFT_TAB = "536863db914b7db1e041b43386e7bb4c"   # 左半亮 = 井巷工程选中
RIGHT_TAB = "99789c8605e7382e8a9cc75c5d53e26c"  # 右半亮 = 人员列表选中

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

def kids(fid):
    return [k for k in tr[fid]["children"] if k in tr]

def child(fid, name):
    for k in kids(fid):
        if name in go[tr[k]["go"]]:
            return k
    return None

def path(*names):
    fid = None
    for n in names:
        if fid is None:
            cand = [f for f in tr if n in go[tr[f]["go"]]]
            fid = cand[0] if cand else None
        else:
            fid = child(fid, n)
        if fid is None:
            raise SystemExit("!! 路径断了: " + n)
    return fid

def comps(tfid):
    gb = docs[tr[tfid]["go"]][1]
    return re.findall(r"fileID: (\d+)", (re.search(r"m_Component:(.*?)\n  m_Layer", gb, re.S) or [None, ""])[1] or "")

def image_comp(tfid):
    for c in comps(tfid):
        if c in docs and "m_Sprite:" in docs[c][1]:
            return c
    return None

def set_active(tfid, v):
    g = tr[tfid]["go"]
    b = docs[g][1]
    nb = re.sub(r"^  m_IsActive: \d", "  m_IsActive: %d" % v, b, count=1, flags=re.M)
    docs[g][1] = nb
    return nb != b

def set_sprite(tfid, guid):
    c = image_comp(tfid)
    if not c:
        return False
    b = docs[c][1]
    nb = re.sub(r"m_Sprite: \{fileID: -?\d+(?:, guid: [0-9a-f]+)?(?:, type: \d+)?\}",
                "m_Sprite: {fileID: 21300000, guid: %s, type: 3}" % guid, b, count=1)
    docs[c][1] = nb
    return nb != b

def set_img_alpha(tfid, a):
    c = image_comp(tfid)
    if not c:
        return False
    b = docs[c][1]
    nb = re.sub(r"(m_Color: \{r: [-0-9.e]+, g: [-0-9.e]+, b: [-0-9.e]+, a: )[-0-9.e]+(\})",
                r"\g<1>%s\2" % a, b, count=1)
    docs[c][1] = nb
    return nb != b

def set_rect(tfid, x, y, w=None, h=None):
    b = docs[tfid][1]
    b = re.sub(r"  m_AnchoredPosition: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
               "  m_AnchoredPosition: {x: %.4f, y: %.4f}" % (x, y), b, count=1)
    if w is not None:
        b = re.sub(r"  m_SizeDelta: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
                   "  m_SizeDelta: {x: %.4f, y: %.4f}" % (w, h), b, count=1)
    docs[tfid][1] = b

def set_scale(tfid, s):
    b = docs[tfid][1]
    nb = re.sub(r"m_LocalScale: \{x: [-0-9.e]+, y: [-0-9.e]+, z: [-0-9.e]+\}",
                "m_LocalScale: {x: %s, y: %s, z: 1}" % (s, s), b, count=1)
    docs[tfid][1] = nb
    return nb != b

bg = path("Left", "bg")
jing = child(bg, "井巷List")
ren = child(bg, "人员List")
shared = child(bg, "tab条")
print("shared tab", shared, "jing", jing, "ren", ren)

# A. 共享 tab 条停用
print("共享tab条 ->0:", set_active(shared, 0))

# B. 井巷List 的 tab 条（克隆体）：左亮 + 归位 + 激活
tab_jing = child(jing, "tab条")
print("井巷List/tab条 sprite->左亮:", set_sprite(tab_jing, LEFT_TAB), "active:", set_active(tab_jing, 1))
set_rect(tab_jing, 1.15, 392.65, 408, 47)

# C. 人员List 的 tab 条：右亮 + 归位
tab_ren = child(ren, "tab条")
print("人员List/tab条 sprite->右亮:", set_sprite(tab_ren, RIGHT_TAB))
set_rect(tab_ren, 1.15, 392.65, 408, 47)

# D. 旧表头隐藏
for lst, label in ((jing, "井巷List"), (ren, "人员List")):
    hdr = child(lst, "Image")
    if hdr:
        set_active(hdr, 0)
        for k in kids(hdr):
            set_active(k, 0)
        print("%s 旧表头 Image + 子文字 已隐藏" % label)

# E. 静态行停用（运行时由 JinghangList 生成真实行）
content = path("Left", "bg", "井巷List", "DeviceList", "Image", "ScrollRect", "Viewport", "Content")
n = 0
for k in kids(content):
    if go[tr[k]["go"]].startswith("RYItem_row"):
        set_active(k, 0)
        n += 1
print("静态行停用:", n)

# F. 行模板对齐设计（运行时克隆的就是它）
tpl = child(child(jing, "DeviceList"), "RYItem")
cp = child(tpl, "ContentPanel")
print("模板", tpl, "ContentPanel", cp)
set_rect(tpl, 198.15, 105.95, 410, 32)
set_rect(cp, 205, -16, 410, 32)
ab = child(cp, "ArrowButton")
print("ArrowButton scale->1:", set_scale(ab, 1), "alpha->0:", set_img_alpha(ab, 0))
set_rect(ab, -132.7, 4.25, 55.3, 32)
chev = child(ab, "chevron")
if chev:
    set_rect(chev, -21.35, -0.2, 20, 10)
tg = child(cp, "Toggle")
set_rect(tg, -130.45, 0.5, 19.1, 19.1)
tx = child(cp, "Text")
set_rect(tx, 53, 0, 300, 30)

out = "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" + "".join(docs[f][1] for f in order)
io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
print("wrote", PREFAB)
