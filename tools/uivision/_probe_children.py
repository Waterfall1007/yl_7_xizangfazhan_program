import re, sys

path = r"..\..\Assets\UIPerfabs\视频panel.prefab"
raw = open(path, encoding="utf-8", errors="replace").read()

trs = {}
for dm in re.finditer(r"--- !u!224 &(\d+)\n(.*?)(?=\n--- )", raw, re.S):
    body = dm.group(2)
    go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
    trs[dm.group(1)] = (go.group(1) if go else "?", body)

gos = {}
act = {}
for dm in re.finditer(r"--- !u!1 &(\d+)\n(.*?)(?=\n--- )", raw, re.S):
    n = re.search(r"m_Name: (.*)", dm.group(2))
    a = re.search(r"m_IsActive: (\d)", dm.group(2))
    gos[dm.group(1)] = (n.group(1).strip() if n else "?")
    act[dm.group(1)] = a.group(1) if a else "?"

target = sys.argv[1] if len(sys.argv) > 1 else "8431188142781180465"
go, body = trs[target]
print(f"node {target} go={go} name={gos.get(go)}")
kids = re.findall(r"- \{fileID: (\d+)\}", body[body.index("m_Children:"):body.index("m_Father:")])
for i, k in enumerate(kids):
    g = trs.get(k, ("?", ""))[0]
    flag = "" if act.get(g) == "1" else "  [INACTIVE]"
    print(f"  [{i}] {k} {gos.get(g, '?')}{flag}")
