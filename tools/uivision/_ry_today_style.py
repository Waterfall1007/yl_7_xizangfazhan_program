# -*- coding: utf-8 -*-
"""今日情况模块：按设计 SVG 规格设置文字样式（字号/颜色/对齐），几何交给 apply_rect.py。

用法：python _ry_today_style.py
只改 7 个 Text 组件的 m_FontSize / m_Alignment / m_Color；不改矩形。
节点用「父名 -> 第 n 个同名子节点」定位，避免同名节点误命中。
"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
ROOT = "今日情况"
BLUE = (0.16470589, 0.94509804, 1.0, 1.0)  # #2AF1FF
WHITE = (1.0, 1.0, 1.0, 1.0)

# (父节点名, 子索引, 期望文本, fs, 颜色, 对齐)
SPEC = [
    ("GameObject", 0, "今日情况", 16, WHITE, 0),
    ("GameObject", 2, "今日入井人数", 12, WHITE, 0),
    ("GameObject", 3, "当前下井人数", 12, WHITE, 0),
    ("今日下井人数", 0, "76", 32, BLUE, 0),
    ("今日下井人数", 1, "人", 16, WHITE, 0),
    ("今日出人数", 0, "37", 32, BLUE, 0),
    ("今日出人数", 1, "人", 16, WHITE, 0),
]

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go, tr, kids = {}, {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c == "1":
        nm = re.search(r"m_Name: (.*)", b)
        if nm:
            go[fid] = unesc(nm.group(1).strip()).strip('"')
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0")
        kids.setdefault(tr[fid]["father"], []).append(fid)

root_tr = next(f for f, v in tr.items() if go.get(v["go"], "") == ROOT)


def child(parent_tr, name):
    for c in kids.get(parent_tr, []):
        if go.get(tr[c]["go"], "").strip() == name:
            return c
    return None


def text_comp(gid):
    for fid, (c, b) in docs.items():
        if c == "114" and re.search(r"m_GameObject: \{fileID: %s\}" % gid, b):
            return fid
    return None


def text_of(b):
    m = re.search(r"m_Text: (.*)", b)
    return unesc(m.group(1).strip()).strip('"') if m else ""


for parent_name, idx, expect, fs, col, align in SPEC:
    p = child(root_tr, parent_name)
    if p is None:
        print("!! 缺父节点", parent_name)
        continue
    ch = [c for c in kids.get(p, []) if c in tr]
    if idx >= len(ch):
        print("!! %s 子节点不足 (idx=%d, n=%d)" % (parent_name, idx, len(ch)))
        continue
    ntr = ch[idx]
    gid = tr[ntr]["go"]
    cfid = text_comp(gid)
    if not cfid:
        print("!! 无 Text 组件", parent_name, idx)
        continue
    b = docs[cfid][1]
    cur = text_of(b)
    if cur != expect:
        print("!! 文本不符：%s[%d] 期望 %r 实际 %r" % (parent_name, idx, expect, cur))
        continue
    b2 = re.sub(r"(m_FontData:\s*\n\s*m_Font:.*?m_FontSize: )(\d+)", lambda m: m.group(1) + str(fs), b, count=1, flags=re.S)
    b2 = re.sub(r"(m_FontData:\s*\n\s*m_Font:.*?m_Alignment: )(\d+)", lambda m: m.group(1) + str(align), b2, count=1, flags=re.S)
    b2 = re.sub(r"(m_FontData:\s*\n\s*m_Font:.*?m_VerticalOverflow: )(\d+)", lambda m: m.group(1) + "0", b2, count=1, flags=re.S)
    b2 = re.sub(r"m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: [^}]+\}",
                "m_Color: {r: %g, g: %g, b: %g, a: %g}" % col, b2, count=1)
    if b2 == b:
        print("   %s[%d] 无变化" % (parent_name, idx))
        continue
    t = t.replace(b, b2)
    docs[cfid][1] = b2
    print("   %-14s[%d] %-8r fs=%-3d align=%d color=%s" % (parent_name, idx, expect, fs, align, col[:3]))

io.open(PREFAB, "w", encoding="utf-8", newline="\n").write(t)
print("已写入")
