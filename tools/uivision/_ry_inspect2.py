# -*- coding: utf-8 -*-
"""人员定位：检查 tab 按钮文字/图片 与 行模板箭头 的细节。"""
import io, re, sys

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
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(cls=c,
                       go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
                       father=f.group(1) if f else "0",
                       children=[x for x in re.findall(r"fileID: (\d+)",
                                 (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or "") if x != "0"],
                       body=b)
    elif c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())

def child(fid, name):
    for k in tr[fid]["children"]:
        if k in tr and name in go.get(tr[k]["go"], ""):
            return k
    return None

def first(name):
    for fid in tr:
        if name in go.get(tr[fid]["go"], ""):
            return fid
    return None

def comps(go_fid):
    out = []
    for fid, (c, b) in docs.items():
        m = re.search(r"m_GameObject: \{fileID: %s\}" % go_fid, b)
        if m and c not in ("1", "224", "4", "222"):
            out.append((c, fid, b))
    return out

def show(tfid, label=""):
    if not tfid:
        print("  <missing>", label); return
    b = tr[tfid]["body"]
    act = "1"
    gb = docs[tr[tfid]["go"]][1]
    act = re.search(r"m_IsActive: (\d)", gb).group(1)
    sc = re.search(r"m_LocalScale: \{x: ([^,]+), y: ([^,]+)", b)
    sz = re.search(r"m_SizeDelta: \{x: ([^,]+), y: ([^}]+)\}", b)
    pos = re.search(r"m_AnchoredPosition: \{x: ([^,]+), y: ([^}]+)\}", b)
    print("  %-14s act=%s scale=(%s,%s) size=(%s,%s) pos=(%s,%s) cls=%s" % (
        go.get(tr[tfid]["go"], "?"), act, sc.group(1), sc.group(2),
        sz.group(1), sz.group(2), pos.group(1), pos.group(2), tr[tfid]["cls"]))
    for c, fid, cb in comps(tr[tfid]["go"]):
        extra = []
        if "m_Color:" in cb:
            extra.append("color=" + cb.split("m_Color:")[1].split("}")[0].replace("\n", "") + "}")
        if "m_Sprite:" in cb:
            sm = re.search(r"m_Sprite: \{fileID: (-?\d+)", cb)
            extra.append("sprite=%s" % (sm.group(1) if sm else "?"))
        if "m_Text:" in cb:
            extra.append("text=" + unesc(re.search(r"m_Text: (.*)", cb).group(1).strip()))
            fd = re.search(r"m_FontData:(.*?)\n  m_", cb, re.S)
            if fd:
                fs = re.search(r"m_FontSize: (\d+)", fd.group(1))
                al = re.search(r"m_Alignment: (\d+)", fd.group(1))
                if fs: extra.append("fs=%s" % fs.group(1))
                if al: extra.append("align=%s" % al.group(1))
        print("      [%s %s] %s" % (c, fid, " ".join(extra)))

bg = child(first("Left"), "bg")
print("== Changebuttons (1) ==")
cb = child(bg, "Changebuttons (1)")
print(" cb", cb)
for name in ("井巷工程", "人员列表"):
    k = child(cb, name)
    print(" button", name, k)
    show(k)
    for c in tr[k]["children"]:
        show(c, "  child")

print("== 行模板 井巷List (2) ==")
jing = child(bg, "井巷List (2)")
tpl = child(child(jing, "DeviceList"), "RYItem")
cp = child(tpl, "ContentPanel")
ab = child(cp, "ArrowButton")
print(" tpl", tpl, "cp", cp, "ab", ab)
show(ab)
for c in tr[ab]["children"]:
    show(c, "  ab-child")
