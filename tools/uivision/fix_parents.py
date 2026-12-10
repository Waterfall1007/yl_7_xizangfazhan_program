import re
P = r"Assets\UIPerfabs\首页perfab.prefab"
src = open(P, encoding="utf-8").read()
DOC = re.compile(r"^--- !u!(\d+) &(\d+).*$", re.M)

def edit(fid, fn):
    global src
    ms = list(DOC.finditer(src))
    for i,m in enumerate(ms):
        if m.group(2)==str(fid):
            s,e = m.start(), (ms[i+1].start() if i+1<len(ms) else len(src))
            body = src[s:e]
            nb = fn(body)
            if nb == body: raise SystemExit(f"无变化 {fid}")
            src = src[:s] + nb + src[e:]
            return
    raise SystemExit(f"fid {fid} 未找到")

# 1) 从 GameObject 的子列表移除 3650 和 天
OLD_PARENT = "4760954163022089563"
CH1 = "2464301107026924556"   # 3650
CH2 = "8821366056124859113"   # 天
def rm(body):
    for c in (CH1, CH2):
        body = body.replace(f"  - {{fileID: {c}}}\n", "", 1)
    return body
edit(OLD_PARENT, rm)
print("已从 GameObject 移除 3650 / 天")

# 2) 把 数字组 登记进 背景图 的子列表
BG = "1886824999800000002"
GROUP = "1886824999900000002"
def addchild(body):
    if f"{{fileID: {GROUP}}}" in body:
        return body
    entry = f"  - {{fileID: {GROUP}}}\n"
    if "m_Children: []" in body:
        return body.replace("m_Children: []", "m_Children:\n" + entry, 1)
    m = re.search(r"m_Children:\n", body)
    if not m: raise SystemExit("背景图无 m_Children")
    return body[:m.end()] + entry + body[m.end():]
edit(BG, addchild)
print("已把 数字组 登记为 背景图 的子节点")

open(P,"w",encoding="utf-8",newline="\n").write(src)
print("文件已写入")
