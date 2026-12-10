# -*- coding: utf-8 -*-
"""按设计 SVG 规格设置 今日情况 模块的文字（字号/颜色/对齐/内容）与插画矩形。

设计规格（来自 安全集成平台-人员定位.svg）：
  x       top≈     fs   fill      text
  68.6    938.9    16   white     今日情况
  130.0   1019.2   12   white     今日入井人数
  313.0   1019.2   12   white     当前下井人数
  133.0   1056.1   32   #2AF1FF   76
  316.0   1056.1   32   #2AF1FF   37
  187.0   1065.7   16   white     人
  369.0   1066.2   16   white     人
"""
import io, re, sys

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
ROOT = "今日情况"

NUM_COL = (0.16470589, 0.94509804, 1.0, 1.0)   # #2AF1FF

# (父节点名 或 根标记, 目标节点名, fs, 颜色, 对齐(TopLeft=0), 绝对矩形 x,y)
SPEC = [
    ("GameObject", "Text (Legacy)", 16, (1, 1, 1, 1), 0, (68.6, 938.9)),
    ("GameObject", "Text (Legacy) (2)", 12, (1, 1, 1, 1), 0, (130.0, 1019.2)),
    ("GameObject", "Text (Legacy) (3)", 12, (1, 1, 1, 1), 0, (313.0, 1019.2)),
    ("今日下井人数", "今日下井人数", 32, NUM_COL, 0, (133.0, 1056.1)),
    ("今日下井人数", "今日下井人数 (1)", 16, (1, 1, 1, 1), 0, (187.0, 1065.7)),
    ("今日出人数", "今日出井人数", 32, NUM_COL, 0, (316.0, 1056.1)),
    ("今日出人数", "今日出井人数 (1)", 16, (1, 1, 1, 1), 0, (369.0, 1066.2)),
]

t = io.open(PREFAB, encoding="utf-8").read()
orig = t
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go, tr, gobody, comps = {}, {}, {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c == "1":
        nm = re.search(r"m_Name: (.*)", b)
        if nm:
            go[fid] = unesc(nm.group(1).strip()).strip('"')
        gobody[fid] = b
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0", body=b)
    if gm and c == "114":
        comps.setdefault(gm.group(1), []).append(fid)

roots = [f for f, v in tr.items() if go.get(v["go"], "") == ROOT]
root_tr = roots[0]
kids = {}
for fid, v in tr.items():
    kids.setdefault(v["father"], []).append(fid)


def child_by_name(parent_tr, name):
    for c in kids.get(parent_tr, []):
        if go.get(tr[c]["go"], "").strip() == name:
            return c
    return None


def find_text_tr(node_tr, name):
    """node_tr 自身或其后代里第一个名为 name 的节点"""
    if go.get(tr[node_tr]["go"], "").strip() == name:
        return node_tr
    for c in kids.get(node_tr, []):
        r = find_text_tr(c, name)
        if r:
            return r
    return None


def abs_parent(tfid):
    """父节点的绝对左上角（只处理全 stretch=False 的祖先链）"""
    x = y = 0.0
    cur = tfid
    chain = []
    while cur in tr and tr[cur]["father"] in tr:
        chain.append(cur)
        cur = tr[cur]["father"]
    chain.append(cur)
    # 从根往下累加
    for fid in reversed(chain):
        b = tr[fid]["body"]
        p = re.search(r"m_AnchoredPosition: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", b)
        s = re.search(r"m_SizeDelta: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", b)
        pv = re.search(r"m_Pivot: \{x: ([^,]+), y: ([^}]+)\}", b)
        px, py = (float(pv.group(1)), float(pv.group(2))) if pv else (0.5, 0.5)
        if p:
            x += float(p.group(1)) - px * (float(s.group(1)) if s else 0.0)
            y += float(p.group(2)) - (1 - py) * (float(s.group(2)) if s else 0.0)
    return x, y


changed = []
for parent_name, node_name, fs, col, align, (ax, ay) in SPEC:
    if parent_name == "GameObject":
        gp = child_by_name(root_tr, "GameObject")
    else:
        gp = child_by_name(root_tr, parent_name)
    if not gp:
        print("!! 找不到父节点", parent_name)
        continue
    ntr = find_text_tr(gp, node_name)
    if not ntr:
        print("!! 找不到节点", node_name, "in", parent_name)
        continue
    gid = tr[ntr]["go"]
    cfid = comps.get(gid, [None])[0]
    if not cfid:
        print("!! 无 Text 组件", node_name)
        continue
    b = docs[cfid][1]
    # 字号 / 对齐 / 颜色
    b2 = re.sub(r"(m_FontData:.*?m_FontSize: )(\d+)", lambda m: m.group(1) + str(fs), b, count=1, flags=re.S)
    b2 = re.sub(r"(m_FontData:.*?m_FontStyle: )(\d+)", r"\g<1>\2", b2, count=1, flags=re.S)
    b2 = re.sub(r"(m_FontData:.*?m_Alignment: )(\d+)", lambda m: m.group(1) + str(align), b2, count=1, flags=re.S)
    b2 = re.sub(r"(m_FontData:.*?m_VerticalOverflow: )(\d+)", lambda m: m.group(1) + "0", b2, count=1, flags=re.S)
    b2 = re.sub(r"m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: [^}]+\}",
                "m_Color: {r: %g, g: %g, b: %g, a: %g}" % col, b2, count=1)
    b2 = re.sub(r"m_RaycastPadding: .*", lambda m: m.group(0), b2)
    t = t.replace(b, b2)
    docs[cfid][1] = b2

    # 矩形：绝对左上 -> 父相对
    tb = tr[ntr]["body"]
    pv = re.search(r"m_Pivot: \{x: ([^,]+), y: ([^}]+)\}", tb)
    px, py = (float(pv.group(1)), float(pv.group(2))) if pv else (0.5, 0.5)
    w = 160.0
    h = max(30.0, fs * 1.6)
    par_x, par_y = abs_parent(ntr)
    ox, oy = ax - par_x, ay - par_y
    # top-left 相对 pos（Unity y 向上，故 pos.y = -(oy) + (1-py)*h）
    posx = ox + px * w
    posy = -oy - (1 - py) * h
    tb2 = re.sub(r"m_SizeDelta: \{x: [^,]+, y: [^}]+\}", "m_SizeDelta: {x: %g, y: %g}" % (w, h), tb, count=1)
    tb2 = re.sub(r"m_AnchoredPosition: \{x: [^,]+, y: [^}]+\}",
                 "m_AnchoredPosition: {x: %g, y: %g}" % (round(posx, 4), round(posy, 4)), tb2, count=1)
    t = t.replace(tb, tb2)
    tr[ntr]["body"] = tb2
    changed.append((node_name, fs, (ax, ay), round(posx, 2), round(posy, 2)))

io.open(PREFAB, "w", encoding="utf-8", newline="\n").write(t)
print("文字规格已更新：")
for c in changed:
    print("   %-18s fs=%-3d abs=(%.1f,%.1f)  pos=(%.2f,%.2f)" % c)
