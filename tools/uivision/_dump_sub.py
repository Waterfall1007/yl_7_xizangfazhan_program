# -*- coding: utf-8 -*-
"""dump 指定子树：名字 / active / Text / Image sprite / 绝对矩形（顶层坐标）。"""
import io, re, sys

PREFAB = sys.argv[1]
ROOT_NAME = sys.argv[2]

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = (m.group(1), m.group(0))

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr, go, comp = {}, {}, {}
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        tr[fid] = dict(go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
                       father=(re.search(r"m_Father: \{fileID: (\d+)\}", b) or [None, "0"])[1],
                       children=re.findall(r"fileID: (\d+)", (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or ""),
                       b=b)
    elif c == "1":
        go[fid] = dict(name=unesc(re.search(r"m_Name: (.*)", b).group(1).strip()),
                       active=re.search(r"m_IsActive: (\d)", b).group(1))
    else:
        comp[fid] = (c, b)

def num(b, key):
    m = re.search(key + r": \{x: ([-0-9.]+), y: ([-0-9.]+)\}", b)
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)

def info(tfid):
    b = tr[tfid]["b"]
    g = go[tr[tfid]["go"]]
    amin, amax = num(b, "m_AnchorMin"), num(b, "m_AnchorMax")
    size = num(b, "m_SizeDelta")
    pos = num(b, "m_AnchoredPosition")
    txt, spr = "", ""
    for c in re.findall(r"fileID: (\d+)", (re.search(r"m_Component:(.*?)\n  m_Layer", docs[tr[tfid]["go"]][1], re.S) or [None, ""])[1] or ""):
        if c not in comp:
            continue
        cc, cb = comp[c]
        if "m_Text:" in cb:
            txt = unesc(re.search(r"m_Text: (.*)", cb).group(1).strip().strip('"'))
        if "m_Sprite:" in cb:
            sp = re.search(r"m_Sprite: \{fileID: (-?\d+)", cb)
            spr = "sprite" if sp and sp.group(1) != "0" else "none"
    return g, amin, amax, size, pos, txt, spr

def find(name, tfid=None):
    for fid, d in tr.items():
        if name in go[d["go"]]["name"] and (tfid is None or d["father"] == tfid):
            return fid
    return None

root = find(ROOT_NAME)
if not root:
    print("!! 找不到", ROOT_NAME); sys.exit(1)

def walk(tfid, depth=0):
    g, amin, amax, size, pos, txt, spr = info(tfid)
    print("%s%-26s act=%s  a=(%g,%g)->(%g,%g) size=(%g,%g) pos=(%g,%g) %s%s" % (
        "  " * depth, g["name"][:26], g["active"], amin[0], amin[1], amax[0], amax[1],
        size[0], size[1], pos[0], pos[1], spr, ("  text=" + txt) if txt else ""))
    for k in tr[tfid]["children"]:
        if k in tr:
            walk(k, depth + 1)

walk(root)
