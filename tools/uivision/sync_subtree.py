"""Copy the visual state of one subtree from one prefab onto the same subtree in another.

Both prefabs must contain the subtree under the same name path; nodes are matched by
their path *relative to the subtree root*, so fileIDs do not have to agree (they do
here, but nothing relies on it).

Copied per node:
  GameObject   m_IsActive
  Transform    m_AnchorMin / m_AnchorMax / m_AnchoredPosition / m_SizeDelta / m_Pivot
  Image        m_Sprite / m_Color / m_RaycastTarget / m_PreserveAspect / m_Type
  Text         m_Text / m_Color / m_FontData / m_LineSpacing / m_SupportRichText
  LayoutGroup  m_Padding / m_ChildAlignment / m_Spacing / m_ChildForceExpand* /
               m_ChildControl* / m_ReverseArrangement
  Fitter       m_HorizontalFit / m_VerticalFit
Scripts and their serialised references are left alone: the target keeps its own.

Usage:
  python sync_subtree.py SRC.prefab DST.prefab ROOT_NAME [--dry-run]
"""
import re
import sys

DOC_RE = re.compile(r"--- !u!(\d+) &(-?\d+)([^\n]*)\n(.*?)(?=\n--- !u!|\Z)", re.S)
GO_RE = re.compile(r"m_GameObject: \{fileID: (-?\d+)\}")
NAME_RE = re.compile(r"m_Name: (.*)")
SCRIPT_RE = re.compile(r"m_Script: \{fileID: \d+, guid: (\w+)")

IMAGE = "fe87c0e1cc204ed48ad3b37840f39efc"
TEXT = "5f7201a12d95ffc409449d95f23cf332"
VLG = "59f8146938fff824cb5fd77236b75775"
HLG = "30649d3a9faa99c48a7b1166b86bf2a0"
GRID = "8a8695521f0d02e499659fee002a26c2"
CSTF = "3245ec927659c4140ac4f8d17403cc18"

SIMPLE_FIELDS = {
    "1": ["m_IsActive"],
    "4": ["m_AnchorMin", "m_AnchorMax", "m_AnchoredPosition", "m_SizeDelta", "m_Pivot"],
    "224": ["m_AnchorMin", "m_AnchorMax", "m_AnchoredPosition", "m_SizeDelta", "m_Pivot"],
}
SCRIPT_FIELDS = {
    IMAGE: ["m_Sprite", "m_Color", "m_RaycastTarget", "m_PreserveAspect", "m_Type"],
    TEXT: ["m_Text", "m_Color", "m_FontData", "m_LineSpacing", "m_SupportRichText"],
    VLG: ["m_Padding", "m_ChildAlignment", "m_Spacing", "m_ChildForceExpandWidth",
          "m_ChildForceExpandHeight", "m_ChildControlWidth", "m_ChildControlHeight",
          "m_ReverseArrangement"],
    HLG: ["m_Padding", "m_ChildAlignment", "m_Spacing", "m_ChildForceExpandWidth",
          "m_ChildForceExpandHeight", "m_ChildControlWidth", "m_ChildControlHeight",
          "m_ReverseArrangement"],
    GRID: ["m_Padding", "m_CellSize", "m_Spacing", "m_StartCorner", "m_StartAxis",
           "m_ChildAlignment", "m_Constraint", "m_ConstraintCount"],
    CSTF: ["m_HorizontalFit", "m_VerticalFit"],
}


class Doc:
    __slots__ = ("cls", "fid", "suffix", "body", "start", "end")

    def __init__(self, cls, fid, suffix, body, start, end):
        self.cls, self.fid, self.suffix = cls, fid, suffix
        self.body, self.start, self.end = body, start, end

    def render(self):
        return f"--- !u!{self.cls} &{self.fid}{self.suffix}\n{self.body}"


def parse(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    docs, order = {}, []
    for m in DOC_RE.finditer(raw):
        body = m.group(4)
        if not body.endswith("\n"):
            body += "\n"
        doc = Doc(int(m.group(1)), m.group(2), m.group(3), body,
                  m.start(), m.end())
        docs[doc.fid] = doc
        order.append(doc.fid)
    return raw, docs, order


def unescape(text):
    text = text.strip().strip("'\"")
    if "\\u" in text:
        try:
            return text.encode("utf-8").decode("unicode_escape")
        except Exception:
            return text
    return text


def build_tree(docs):
    names, trs = {}, {}
    for fid, doc in docs.items():
        if doc.cls == 1:
            m = NAME_RE.search(doc.body)
            names[fid] = unescape(m.group(1)) if m else "?"
        elif doc.cls in (4, 224):
            go = GO_RE.search(doc.body)
            father = re.search(r"m_Father: \{fileID: (-?\d+)\}", doc.body)
            children = re.search(r"m_Children:\n((?:\s*- \{fileID: -?\d+\}\n)+)",
                                 doc.body)
            kids = re.findall(r"fileID: (-?\d+)", children.group(1)) if children else []
            trs[fid] = (go.group(1) if go else None,
                        father.group(1) if father else None, kids)
    return names, trs


def paths(names, trs):
    root = next((f for f, t in trs.items() if t[1] in (None, "0")), None)
    out = {}

    def walk(fid, prefix, seen):
        go = trs[fid][0]
        name = names.get(go, "?")
        n = seen.get(name, 0) + 1
        seen = dict(seen)
        seen[name] = n
        label = name if n == 1 else f"{name}#{n}"
        path = f"{prefix}/{label}" if prefix else label
        out[path] = (fid, go)
        for kid in trs[fid][2]:
            if kid in trs:
                walk(kid, path, seen)

    if root:
        walk(root, "", {})
    return out


def field_block(body, field):
    m = re.search(rf"^([ \t]*){re.escape(field)}:.*\n(?:\1[ \t]+.*\n)*", body, re.M)
    return m


def copy_fields(src_body, dst_body, fields):
    copied = []
    for field in fields:
        m = field_block(src_body, field)
        if not m:
            continue
        d = field_block(dst_body, field)
        if not d:
            continue
        dst_body = dst_body[:d.start()] + m.group(0) + dst_body[d.end():]
        copied.append(field)
    return dst_body, copied


def main():
    src_path, dst_path, root_name = sys.argv[1], sys.argv[2], sys.argv[3]
    dry = "--dry-run" in sys.argv

    _, s_docs, _ = parse(src_path)
    d_raw, d_docs, d_order = parse(dst_path)
    s_names, s_trs = build_tree(s_docs)
    d_names, d_trs = build_tree(d_docs)
    s_paths = paths(s_names, s_trs)
    d_paths = paths(d_names, d_trs)

    s_root = next((p for p in s_paths if p == root_name or p.endswith("/" + root_name)), None)
    d_root = next((p for p in d_paths if p == root_name or p.endswith("/" + root_name)), None)
    if not s_root or not d_root:
        print(f"root {root_name!r} not found (src={s_root} dst={d_root})")
        return 1

    s_prefix, d_prefix = s_root + "/", d_root + "/"
    pairs, missing = [], []
    for sp, (sfid, sgo) in s_paths.items():
        if sp != s_root and not sp.startswith(s_prefix):
            continue
        rel = sp[len(s_prefix):] if sp != s_root else ""
        dp = d_prefix + rel if rel else d_root
        if dp in d_paths:
            pairs.append((sp, d_paths[dp][0], d_paths[dp][1]))
        else:
            missing.append(sp)

    def comps(docs):
        out = {}
        for fid, doc in docs.items():
            if doc.cls in (1, 4, 224):
                continue
            m = GO_RE.search(doc.body)
            if m:
                out.setdefault(m.group(1), []).append(fid)
        return out

    s_comps, d_comps = comps(s_docs), comps(d_docs)

    def key_of(doc):
        if doc.cls == 114:
            m = SCRIPT_RE.search(doc.body)
            return m.group(1) if m else "?"
        return str(doc.cls)

    touched, changed = set(), 0
    for sp, dtr, dgo in pairs:
        str_fid, sgo = s_paths[sp]
        if not sgo or not dgo:
            continue
        for sfid, dfid in ((str_fid, dtr), (sgo, dgo)):
            fields = SIMPLE_FIELDS.get(str(s_docs[sfid].cls), [])
            new_body, copied = copy_fields(s_docs[sfid].body, d_docs[dfid].body, fields)
            if copied:
                d_docs[dfid].body = new_body
                touched.add(dfid)
                changed += 1
        smap = {key_of(s_docs[c]): c for c in s_comps.get(sgo, [])}
        dmap = {key_of(d_docs[c]): c for c in d_comps.get(dgo, [])}
        for key, sfid in smap.items():
            if key not in SCRIPT_FIELDS or key not in dmap:
                continue
            dfid = dmap[key]
            new_body, copied = copy_fields(s_docs[sfid].body, d_docs[dfid].body,
                                           SCRIPT_FIELDS[key])
            if copied:
                d_docs[dfid].body = new_body
                touched.add(dfid)
                changed += 1

    print(f"matched {len(pairs)} node(s), {changed} document(s) updated")
    for miss in missing:
        print(f"  MISSING in target: {miss}")

    if dry:
        return 0

    pieces = []
    pos = 0
    for fid in d_order:
        doc = d_docs[fid]
        pieces.append(d_raw[pos:doc.start])
        pieces.append(doc.render())
        pos = doc.end
    pieces.append(d_raw[pos:])
    with open(dst_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join(pieces))
    print(f"wrote {dst_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
