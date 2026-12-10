# -*- coding: utf-8 -*-
"""人员定位：把 tab 文字/按钮对齐到 视频监控 左上角同款，并修好 chevron 的 alpha。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]
order = list(docs)


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go = {}
for fid, (c, b) in docs.items():
    if c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())

tr_of_go = {}
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
        if gm:
            tr_of_go[gm.group(1)] = fid

comps_of_go = {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if gm:
        comps_of_go.setdefault(gm.group(1), []).append((c, fid))


def set_anchored(tfid, x, y, w=None, h=None):
    b = docs[tfid][1]
    b = re.sub(r"  m_AnchoredPosition: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
               "  m_AnchoredPosition: {x: %.4f, y: %.4f}" % (x, y), b, count=1)
    if w is not None:
        b = re.sub(r"  m_SizeDelta: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
                   "  m_SizeDelta: {x: %.4f, y: %.4f}" % (w, h), b, count=1)
    docs[tfid][1] = b


def set_active(gid, on):
    b = docs[gid][1]
    docs[gid][1] = re.sub(r"m_IsActive: \d", "m_IsActive: %d" % (1 if on else 0), b, count=1)


def set_text_style(gid, fs, align, rgba):
    for c, fid in comps_of_go.get(gid, []):
        if c != "114":
            continue
        b = docs[fid][1]
        if "m_Text:" not in b:
            continue
        b = re.sub(r"(m_FontData:.*?m_FontSize: )\d+", r"\g<1>%d" % fs, b, count=1, flags=re.S)
        b = re.sub(r"(m_FontData:.*?m_Alignment: )\d+", r"\g<1>%d" % align, b, count=1, flags=re.S)
        b = re.sub(r"m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: [^}]+\}",
                   "m_Color: {r: %.6f, g: %.6f, b: %.6f, a: %.6f}" % rgba, b, count=1)
        docs[fid][1] = b


def set_alpha(gid, a):
    for c, fid in comps_of_go.get(gid, []):
        if c != "114":
            continue
        b = docs[fid][1]
        if "m_Color:" not in b:
            continue
        b = re.sub(r"m_Color: \{r: ([^,]+), g: ([^,]+), b: ([^,]+), a: [^}]+\}",
                   lambda m: "m_Color: {r: %s, g: %s, b: %s, a: %.6f}" % (m.group(1), m.group(2), m.group(3), a),
                   b, count=1)
        docs[fid][1] = b


TAB = (0.819608, 0.870588, 0.937255, 1.0)

# 1) tab 按钮矩形与显隐交给 apply_rect.py（要按父节点反解锚点，见命令行）

# 2) 两个 tab 文字：与视频监控同款（fs16 / MiddleLeft / #D1DEEF / 同 sizeDelta 与 pos 规律）
texts = {}
for gid, nm in go.items():
    if nm.strip('"') not in ("井巷工程", "人员列表"):
        continue
    for c, fid in comps_of_go.get(gid, []):
        if c == "114" and "m_Text:" in docs[fid][1]:
            txt = unesc(re.search(r"m_Text: (.*)", docs[fid][1]).group(1).strip()).strip('"')
            texts.setdefault(txt, []).append(gid)

for txt, gids in texts.items():
    for gid in gids:
        tf = tr_of_go.get(gid)
        if not tf:
            continue
        b = docs[tf][1]
        if "m_AnchorMax: {x: 1, y: 1}" not in b:
            continue          # 只处理 stretch 的子文字（按钮内的文字）
        if txt == "井巷工程":
            set_anchored(tf, 16.65, -2, -96.7, -17)
        elif txt == "人员列表":
            set_anchored(tf, 15.7, -2, -97, -17)
        set_text_style(gid, 16, 3, TAB)
        print("text fixed:", txt, gid)

# 3) chevron 的 alpha（模板 + 22 行）
n = 0
for gid, nm in go.items():
    if nm == "chevron":
        set_alpha(gid, 1.0)
        n += 1
print("chevron alpha -> 1:", n)

out = "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" + "".join(docs[f][1] for f in order)
io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
print("wrote", PREFAB)
