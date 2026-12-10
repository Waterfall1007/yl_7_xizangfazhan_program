# -*- coding: utf-8 -*-
"""在指定 prefab 里按关键字找 GO，并打印其子树骨架。"""
import io, re, sys

PREFAB = sys.argv[1]
KEYS = sys.argv[2].split(",")
MAXD = int(sys.argv[3]) if len(sys.argv) > 3 else 6

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


go, tr = {}, {}
for fid, (c, b) in docs.items():
    gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", b)
    if c == "1":
        nm = re.search(r"m_Name: (.*)", b)
        if nm:
            go[fid] = unesc(nm.group(1).strip())
    elif c in ("224", "4") and gm:
        f = re.search(r"m_Father: \{fileID: (\d+)\}", b)
        tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0", body=b,
                       children=[x for x in re.findall(r"fileID: (\d+)",
                                 (re.search(r"m_Children:(.*?)\n  m_Father:", b, re.S) or [None, ""])[1] or "") if x != "0"])

tr_of_go = {v["go"]: k for k, v in tr.items()}


def info(tfid):
    b = tr[tfid]["body"]
    sz = re.search(r"m_SizeDelta: \{x: ([^,]+), y: ([^}]+)\}", b)
    pos = re.search(r"m_AnchoredPosition: \{x: ([^,]+), y: ([^}]+)\}", b)
    gb = docs[tr[tfid]["go"]][1]
    act = re.search(r"m_IsActive: (\d)", gb)
    return "act=%s size=(%s,%s) pos=(%s,%s)" % (
        act.group(1) if act else "?",
        sz.group(1) if sz else "?", sz.group(2) if sz else "?",
        pos.group(1) if pos else "?", pos.group(2) if pos else "?")


def textof(gid):
    for fid, (c, b) in docs.items():
        if c == "114" and "m_Text:" in b:
            if re.search(r"m_GameObject: \{fileID: %s\}" % gid, b):
                return unesc(re.search(r"m_Text: (.*)", b).group(1).strip()).strip('"')
    return ""


def spriteof(gid):
    for fid, (c, b) in docs.items():
        if c == "114" and "m_Sprite:" in b:
            if re.search(r"m_GameObject: \{fileID: %s\}" % gid, b):
                sp = re.search(r"m_Sprite: \{fileID: (-?\d+), guid: (\w+)", b)
                if sp and sp.group(2) != "0":
                    return sp.group(2)
    return ""


def walk(tfid, d=0):
    gid = tr[tfid]["go"]
    nm = go.get(gid, "?")
    extra = []
    tx = textof(gid)
    if tx:
        extra.append("text=%r" % tx)
    sp = spriteof(gid)
    if sp:
        extra.append("sprite=%s" % sp[:12])
    print("%s%-26s %s %s" % ("  " * d, nm, info(tfid), " ".join(extra)))
    if d >= MAXD:
        return
    for c in tr[tfid]["children"]:
        if c in tr:
            walk(c, d + 1)


hits = []
for tfid, v in tr.items():
    nm = go.get(v["go"], "")
    if any(k in nm for k in KEYS):
        hits.append(tfid)
print("hits:", [(go.get(tr[h]["go"]), h) for h in hits])
for h in hits:
    # 只打印最上层命中（父链里没有别的命中）
    cur = tr[h]["father"]
    anc_hit = False
    for _ in range(12):
        if cur not in tr:
            break
        if any(k in go.get(tr[cur]["go"], "") for k in KEYS):
            anc_hit = True
            break
        cur = tr[cur]["father"]
    if anc_hit:
        continue
    print("\n=== root:", go.get(tr[h]["go"]), h, "===")
    walk(h)
