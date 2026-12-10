# -*- coding: utf-8 -*-
"""打印两个 prefab 里「今日情况」子树的所有组件（含脚本 guid / sprite guid / 文字样式）。"""
import io, re, sys

def load(p):
    t = io.open(p, encoding="utf-8").read()
    docs = {}
    for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
        docs[m.group(2)] = [m.group(1), m.group(0)]
    return t, docs

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

def build(docs):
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
                           children=[x for x in re.findall(r"fileID: (\d+)", ch.group(1) if ch else "") if x != "0"],
                           body=b)
    comps = {}
    for fid, (c, b) in docs.items():
        gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
        if gm and c not in ("1", "4", "224", "1001"):
            comps.setdefault(gm.group(1), []).append((c, fid, b))
    return go, tr, comps

def describe(c, b):
    if c == "114" and "m_Sprite:" in b:
        sp = re.search(r"m_Sprite: \{fileID: (-?\d+), guid: (\w+)", b)
        col = re.search(r"m_Color: \{r: ([^,]+), g: ([^,]+), b: ([^,]+), a: ([^}]+)\}", b)
        typ = re.search(r"m_Type: (\d)", b)
        c4 = ",".join(x.strip() for x in col.groups()) if col else "?"
        return "Image sprite=%s type=%s color=(%s)" % (
            (sp.group(2)[:12] if sp and sp.group(2) != "0" else "None"),
            typ.group(1) if typ else "?", c4)
    m = re.search(r"m_Script: \{fileID: (-?\d+), guid: (\w+)", b)
    if m:
        return "MonoBehaviour guid=%s" % m.group(2)
    return {"222": "CanvasRenderer", "223": "Canvas", "95": "Animator",
            "111": "Animation", "225": "CanvasGroup"}.get(c, "class " + c)

def textinfo(comps, gid):
    out = []
    for c, fid, b in comps.get(gid, []):
        if c == "114" and "m_Text:" in b:
            tx = unesc(re.search(r"m_Text: (.*)", b).group(1).strip()).strip('"')
            fd = re.search(r"m_FontData:(.*?)m_Text:", b, re.S)
            fs = re.search(r"m_FontSize: (\d+)", fd.group(1)) if fd else None
            al = re.search(r"m_Alignment: (\d+)", fd.group(1)) if fd else None
            col = re.search(r"m_Color: \{r: ([^,]+), g: ([^,]+), b: ([^,]+), a: ([^}]+)\}", b)
            out.append("Text %r fs=%s align=%s color=(%s)" % (
                tx, fs.group(1) if fs else "?", al.group(1) if al else "?",
                ",".join(x.strip() for x in col.groups()) if col else "?"))
    return out

for path in sys.argv[1:]:
    t, docs = load(path)
    go, tr, comps = build(docs)
    roots = [f for f, v in tr.items() if go.get(v["go"], "") == "今日情况"]
    print("\n########", path, "roots:", roots)
    for r in roots:
        def walk(f, d=0):
            gid = tr[f]["go"]
            b = tr[f]["body"]
            sz = re.search(r"m_SizeDelta: \{x: ([^,]+), y: ([^}]+)\}", b)
            pos = re.search(r"m_AnchoredPosition: \{x: ([^,]+), y: ([^}]+)\}", b)
            sc = re.search(r"m_LocalScale: \{x: ([^,]+), y: ([^,]+)", b)
            act = re.search(r"m_IsActive: (\d)", docs[gid][1])
            kinds = [describe(c, bb) for c, _, bb in comps.get(gid, [])]
            print("%s%-24s act=%s size=(%s,%s) pos=(%s,%s) scale=(%s,%s) | %s" % (
                "  " * d, go.get(gid, "?"), act.group(1) if act else "?",
                sz.group(1) if sz else "?", sz.group(2) if sz else "?",
                pos.group(1) if pos else "?", pos.group(2) if pos else "?",
                sc.group(1) if sc else "1", sc.group(2) if sc else "1",
                "; ".join(kinds)))
            for extra in textinfo(comps, gid):
                print("%s   %s" % ("  " * d, extra))
            if d >= 4:
                return
            for c in tr[f]["children"]:
                if c in tr:
                    walk(c, d + 1)
        walk(r)
