# -*- coding: utf-8 -*-
"""跨 prefab 深拷贝一棵子树（含全部子节点/组件），替换目标 prefab 里同名子树。

用法:
  python _import_sub.py <源prefab> <源子树根名字> <目标prefab> <目标父节点路径> [--replace]

--replace 时：目标里同名的子树（目标父节点的子节点中名字相同的那个）会被整棵删除后替换。
所有新文档分配全新 fileID（>= 2^62 区间递增，保证不与现有冲突）。
"""
import io, re, sys, random

src_path, src_name, dst_path, dst_parent = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
REPLACE = "--replace" in sys.argv

DOC_RE = re.compile(r"^--- !u!(\d+) &(\d+)(.*?)(?=^--- !u!|\Z)", re.S | re.M)


def split_docs(text):
    head_end = text.find("--- !u!")
    head = text[:head_end]
    docs = []
    for m in DOC_RE.finditer(text):
        docs.append([m.group(1), m.group(2), m.group(0)])
    return head, docs


def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)


def index(docs):
    """返回 go名字表、transform表（go/father/children）、go->组件fid列表"""
    go, tr, comps = {}, {}, {}
    for cls, fid, body in docs:
        gm = re.search(r"m_GameObject: \{fileID: (\d+)\}", body)
        if cls == "1":
            nm = re.search(r"m_Name: (.*)", body)
            if nm:
                go[fid] = unesc(nm.group(1).strip()).strip('"')
        elif cls in ("224", "4") and gm:
            f = re.search(r"m_Father: \{fileID: (\d+)\}", body)
            ch = re.search(r"m_Children:(.*?)\n  m_Father:", body, re.S)
            tr[fid] = dict(go=gm.group(1), father=f.group(1) if f else "0",
                           children=[x for x in re.findall(r"fileID: (\d+)", ch.group(1) if ch else "") if x != "0"])
        if gm and cls not in ("1", "4", "224", "1001"):
            comps.setdefault(gm.group(1), []).append(fid)
    return go, tr, comps


def tr_of_go(tr):
    return {v["go"]: k for k, v in tr.items()}


# ---------- 源 ----------
src_text = io.open(src_path, encoding="utf-8").read()
src_head, src_docs = split_docs(src_text)
src_go, src_tr, src_comps = index(src_docs)
src_body = {fid: body for _, fid, body in src_docs}

roots = [t for t, v in src_tr.items() if src_go.get(v["go"], "") == src_name]
if src_name.isdigit() and src_name in src_tr:
    roots = [src_name]          # 用 transform fileID 精确指定，避免重名取错
if not roots:
    sys.exit("源 prefab 里找不到名为 %r 的子树根" % src_name)
src_root = roots[0]
src_go_name = src_go.get(src_tr[src_root]["go"], "")
if len(roots) > 1:
    sys.exit("源 prefab 里有 %d 个同名子树根 %r，请改用 transform fileID" % (len(roots), src_name))

# 收集子树所有文档
collect = []


def walk(tfid):
    gid = src_tr[tfid]["go"]
    collect.append(gid)
    for c in src_comps.get(gid, []):
        collect.append(c)
    collect.append(tfid)
    for ch in src_tr[tfid]["children"]:
        if ch in src_tr:
            walk(ch)


walk(src_root)
print("源子树文档数:", len(collect))

# ---------- 目标 ----------
dst_text = io.open(dst_path, encoding="utf-8").read()
dst_head, dst_docs = split_docs(dst_text)
dst_go, dst_tr, dst_comps = index(dst_docs)
dst_body = {fid: body for _, fid, body in dst_docs}
dst_cls = {fid: cls for cls, fid, _ in dst_docs}

# 找目标父节点（按名字路径，最后一段是父节点名）
seg = dst_parent.split("/")[-1].strip('"')
if seg.isdigit() and seg in dst_tr:
    dst_parent_tr = seg
    print("父节点按 fileID:", seg)
else:
    cands = [t for t, v in dst_tr.items() if dst_go.get(v["go"], "") == seg]
    if not cands:
        sys.exit("目标 prefab 里找不到父节点 %r" % seg)
    if len(cands) > 1:
        print("!! 父节点重名，取第一个:", cands[0])
    dst_parent_tr = cands[0]

# 待删除的旧子树
removed = []
if REPLACE:
    olds = [c for c in dst_tr[dst_parent_tr]["children"]
            if c in dst_tr and dst_go.get(dst_tr[c]["go"], "") == src_go_name]
    if olds:
        stack = [olds[0]]
        while stack:
            t = stack.pop()
            gid = dst_tr[t]["go"]
            removed.append(gid)
            removed.extend(dst_comps.get(gid, []))
            removed.append(t)
            stack.extend([c for c in dst_tr[t]["children"] if c in dst_tr])
        print("待删除旧子树文档数:", len(removed), "根:", src_name)

# 新 fileID 分配
used = set(dst_body.keys()) | set(src_body.keys())
maxid = max(int(x) for x in dst_body.keys())
base = 6 * 10 ** 18 + random.randint(1, 10 ** 6) * 1000
mapping = {}
nxt = base
for fid in collect:
    while str(nxt) in used:
        nxt += 1
    mapping[fid] = str(nxt)
    used.add(str(nxt))
    nxt += 1

# 生成新文档
new_blocks = []
for fid in collect:
    body = src_body[fid]
    # 重映射所有 {fileID: N} 引用（仅子树内部）
    def rep(m):
        old = m.group(1)
        return "{fileID: %s}" % mapping.get(old, old)

    body2 = re.sub(r"\{fileID: (-?\d+)\}", rep, body)
    # 文档头的 fileID 也要换成新 id，否则引用全部悬空
    body2 = re.sub(r"^(--- !u!\d+ &)(\d+)", lambda m: m.group(1) + mapping[m.group(2)], body2, count=1, flags=re.M)
    new_blocks.append(body2)

# 根 transform：改父节点
new_root_tr = mapping[src_root]
new_root_go = mapping[src_tr[src_root]["go"]]
for i, b in enumerate(new_blocks):
    if b.startswith("--- !u!224 &%s" % new_root_tr) or b.startswith("--- !u!4 &%s" % new_root_tr):
        b2 = re.sub(r"m_Father: \{fileID: -?\d+\}", "m_Father: {fileID: %s}" % dst_parent_tr, b)
        new_blocks[i] = b2

# 父节点 m_Children 更新：删除旧 fid、加入新 fid（放在原位置）
pb = dst_body[dst_parent_tr]
ch_m = re.search(r"(m_Children:)(.*?)(\n  m_Father:)", pb, re.S)
ch_ids = [x for x in re.findall(r"fileID: (\d+)", ch_m.group(2)) if x != "0"]
if REPLACE and removed:
    old_root_tr = [t for t in removed if t in dst_tr and dst_go.get(dst_tr[t]["go"], "") == src_go_name][0]
    idx = ch_ids.index(old_root_tr) if old_root_tr in ch_ids else len(ch_ids)
    ch_ids = [x for x in ch_ids if x != old_root_tr]
else:
    idx = len(ch_ids)
ch_ids.insert(idx, new_root_tr)
new_list = "".join("\n  - {fileID: %s}" % x for x in ch_ids) if ch_ids else " []"
pb2 = pb[:ch_m.start(2)] + new_list + pb[ch_m.end(2):]
dst_body[dst_parent_tr] = pb2

# 输出
out = [dst_head]
for cls, fid, _ in dst_docs:
    if fid in removed:
        continue
    out.append(dst_body.get(fid, _))
out.extend(new_blocks)
io.open(dst_path, "w", encoding="utf-8", newline="\n").write("".join(out))
print("写入完成:", dst_path)
print("新根 transform:", new_root_tr, " GO:", new_root_go)

