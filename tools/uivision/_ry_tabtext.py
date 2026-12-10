# -*- coding: utf-8 -*-
"""人员定位：把两个 tab 文字对齐到 视频监控 左上角同款（fs16 / MiddleLeft / #D1DEEF / 同一套 sizeDelta+pos）。"""
import io, re

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]
order = list(docs)


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go, tr = {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0", body=b)

tr_of_go = {v["go"]: k for k, v in tr.items()}


def up(tfid, n):
    cur = tfid
    for _ in range(n):
        cur = tr[cur]["father"]
        if cur not in tr:
            return None
    return cur


TAB_GO = "5377723792995839552"     # Changebuttons (1)
TAB = (0.819608, 0.870588, 0.937255, 1.0)

fixed = 0
for fid, (c, b) in docs.items():
    if c != "114" or "m_Text:" not in b:
        continue
    txt = unesc(re.search(r"m_Text: (.*)", b).group(1).strip()).strip('"')
    if txt not in ("井巷工程", "人员列表"):
        continue
    gid = re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1)
    tf = tr_of_go.get(gid)
    if not tf:
        continue
    par = up(tf, 2)
    if not par or go.get(tr[par]["go"], "").strip('"') != "Changebuttons (1)":
        continue      # 只处理 tab 条里的两个文字
    # 与视频监控同款：stretch 锚点 + 同一套 sizeDelta / anchoredPosition
    nb = re.sub(r"  m_AnchoredPosition: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
                "  m_AnchoredPosition: {x: %.4f, y: -2}" % (16.65 if txt == "井巷工程" else 15.7),
                tr[tf]["body"], count=1)
    nb = re.sub(r"  m_SizeDelta: \{x: [-0-9.e]+, y: [-0-9.e]+\}",
                "  m_SizeDelta: {x: %.4f, y: -17}" % (-96.7 if txt == "井巷工程" else -97),
                nb, count=1)
    docs[tf][1] = nb
    # 字号 / 对齐 / 颜色
    nb = re.sub(r"(m_FontData:.*?m_FontSize: )\d+", r"\g<1>16", b, count=1, flags=re.S)
    nb = re.sub(r"(m_FontData:.*?m_Alignment: )\d+", r"\g<1>3", nb, count=1, flags=re.S)
    nb = re.sub(r"m_Color: \{r: [^,]+, g: [^,]+, b: [^,]+, a: [^}]+\}",
                "m_Color: {r: %.6f, g: %.6f, b: %.6f, a: %.6f}" % TAB, nb, count=1)
    docs[fid][1] = nb
    fixed += 1
    print("fixed tab text:", txt, "GO", gid, "transform", tf)

out = "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n" + "".join(docs[f][1] for f in order)
io.open(PREFAB, "w", encoding="utf-8", newline="").write(out)
print("fixed", fixed, "-> wrote", PREFAB)
