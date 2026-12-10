# -*- coding: utf-8 -*-
"""对比 视频panel / 人员panel 的 tab 文字（字号/颜色/字体/矩形/对齐）与 chevron。"""
import io, re, json

IDX = json.load(io.open(r"tools\uivision\out\guid_index.json", encoding="utf-8-sig"))


def load(p):
    t = io.open(p, encoding="utf-8").read()
    docs = {}
    for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
        docs[m.group(2)] = [m.group(1), m.group(0)]
    return docs


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


def index(docs):
    tr, go, comps = {}, {}, {}
    for fid, (c, b) in docs.items():
        gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
        if c in ("224", "4"):
            if not gm:
                continue
            f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
            tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0",
                           children=[x for x in re.findall(r"fileID: (\d+)",
                                     (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or "") if x != "0"],
                           body=b)
        elif c == "1":
            nm = re.search(r"m_Name: (.*)", b)
            if nm:
                go[fid] = unesc(nm.group(1).strip())
        elif gm:
            comps.setdefault(gm.group(1), []).append((c, fid, b))
    return tr, go, comps


def rectof(tr, g):
    for f, v in tr.items():
        if v["go"] == g:
            b = v["body"]
            gs = lambda k: (re.search(k + r": \{x: ([^,]+), y: ([^}]+)\}", b) or [None, "?", "?"])
            sz, pos = gs("m_SizeDelta"), gs("m_AnchoredPosition")
            an = re.search(r"m_AnchorMin: \{x: ([^,]+), y: ([^}]+)\}", b)
            ax = re.search(r"m_AnchorMax: \{x: ([^,]+), y: ([^}]+)\}", b)
            return dict(size=(sz[1], sz[2]), pos=(pos[1], pos[2]),
                        amin=(an.group(1), an.group(2)) if an else ("?", "?"),
                        amax=(ax.group(1), ax.group(2)) if ax else ("?", "?"))
    return None


def report(prefab, tag):
    docs = load(prefab)
    tr, go, comps = index(docs)
    print("\n==== %s ====" % tag)
    for g, cl in comps.items():
        for c, fid, b in cl:
            if "m_Text:" not in b:
                continue
            txt = unesc(re.search(r"m_Text: (.*)", b).group(1).strip()).strip('"')
            if txt not in ("井巷工程", "人员列表", "设备列表"):
                continue
            fd = re.search(r"m_FontData:(.*?)\n  m_", b, re.S).group(1)
            col = re.search(r"m_Color: \{r: ([^,]+), g: ([^,]+), b: ([^,]+), a: ([^}]+)\}", b)
            fs = re.search(r"m_FontSize: (\d+)", fd).group(1)
            al = re.search(r"m_Alignment: (\d+)", fd).group(1)
            fo = re.search(r"m_Font: \{fileID: (-?\d+), guid: (\w+)", fd)
            r = rectof(tr, g)
            print("  text %-6s fs=%s align=%s color=(%.3f,%.3f,%.3f,%.3f) rect=%s font=%s" % (
                txt, fs, al, float(col.group(1)), float(col.group(2)), float(col.group(3)), float(col.group(4)),
                r, (IDX.get(fo.group(2), fo.group(2)) if fo else "?")))
    for g, cl in comps.items():
        if go.get(g) != "chevron":
            continue
        r = rectof(tr, g)
        for c, fid, b in cl:
            if "m_Color:" in b:
                col = re.search(r"m_Color: \{r: ([^,]+), g: ([^,]+), b: ([^,]+), a: ([^}]+)\}", b)
                sp = re.search(r"m_Sprite: \{fileID: (-?\d+), guid: (\w+)", b)
                print("  chevron a=%s rect=%s sprite=%s" % (
                    col.group(4), r, (IDX.get(sp.group(2), "?").split("Assets")[-1] if sp else "?")))
                break


report(r"Assets\UIPerfabs\视频panel.prefab", "视频panel")
report(r"Assets\UIPerfabs\人员panel.prefab", "人员panel")
