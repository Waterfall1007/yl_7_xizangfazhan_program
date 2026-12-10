"""Parse a Unity prefab/scene YAML into an indented tree with RectTransform geometry.

Unity YAML is regular enough to read with targeted regexes, which is far cheaper
(and far more reliable) than dumping thousands of raw lines into context.

Usage:
  python prefab_tree.py Assets/UIPerfabs/首页perfab.prefab [--depth 4]
                         [--grep 文字] [--text] [--rect] [--flat]

Columns:  name  [flags]  pos(x,y)  size(w,h)  anchor(min->max)  pivot
"""
import argparse
import re
import sys

DOC_RE = re.compile(r"^--- !u!(\d+) &(\d+)", re.M)

RE_NAME = re.compile(r"^  m_Name: (.*)$", re.M)
RE_ACTIVE = re.compile(r"^  m_IsActive: (\d)", re.M)
RE_GO = re.compile(r"^  m_GameObject: \{fileID: (-?\d+)\}", re.M)
RE_FATHER = re.compile(r"^  m_Father: \{fileID: (-?\d+)\}", re.M)
RE_CHILDREN = re.compile(r"^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)+)", re.M)
RE_CHILD_ID = re.compile(r"fileID: (-?\d+)")
RE_POS = re.compile(r"^  m_AnchoredPosition: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", re.M)
RE_SIZE = re.compile(r"^  m_SizeDelta: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", re.M)
RE_AMIN = re.compile(r"^  m_AnchorMin: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", re.M)
RE_AMAX = re.compile(r"^  m_AnchorMax: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", re.M)
RE_PIVOT = re.compile(r"^  m_Pivot: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+)\}", re.M)
RE_SCALE = re.compile(r"^  m_LocalScale: \{x: (-?[\d.eE+-]+), y: (-?[\d.eE+-]+), z: (-?[\d.eE+-]+)\}", re.M)
RE_COLOR = re.compile(r"^  m_Color: \{r: ([\d.eE+-]+), g: ([\d.eE+-]+), b: ([\d.eE+-]+), a: ([\d.eE+-]+)\}", re.M)
RE_FONTCOLOR = re.compile(r"^  m_fontColor: \{r: ([\d.eE+-]+), g: ([\d.eE+-]+), b: ([\d.eE+-]+), a: ([\d.eE+-]+)\}", re.M)
# TextMeshPro uses m_Text, legacy UnityEngine.UI.Text uses m_text
RE_TEXT = re.compile(r"^  m_[Tt]ext: (.*)$", re.M)
# Legacy UnityEngine.UI.Text keeps its font settings inside m_FontData (4-space
# indent); TextMeshPro keeps them flat. Support both.
RE_FONTSIZE = re.compile(r"^(?:  m_fontSize|    m_FontSize): ([\d.eE+-]+)", re.M)
RE_ALIGNMENT = re.compile(r"^    m_Alignment: (\d+)", re.M)
RE_FONT = re.compile(r"^    m_Font: \{fileID: -?\d+, guid: (\w+)", re.M)
RE_SPRITE = re.compile(r"^  m_Sprite: \{fileID: (-?\d+), guid: (\w+)", re.M)
RE_SCRIPT = re.compile(r"^  m_Script: \{fileID: (-?\d+), guid: (\w+)", re.M)
RE_PREFAB_SRC = re.compile(r"^  m_SourcePrefab: \{fileID: \d+, guid: (\w+)", re.M)
RE_PID_GO = re.compile(r"m_TransformParent: \{fileID: (-?\d+)\}")
RE_PID_POS = re.compile(r"propertyPath: m_AnchoredPosition\.x\n\s+value: (-?[\d.eE+-]+)")

_UNESC = re.compile(r"\\u([0-9a-fA-F]{4})|\\n|\\r|\\t|\\\"|\\\\")


def unescape(s: str) -> str:
    """Decode Unity YAML double-quoted scalar escapes (\\uXXXX, \\n, \\", \\\\)."""
    def rep(m):
        t = m.group(0)
        if len(t) > 2:
            return chr(int(m.group(1), 16))
        return {"\\n": "\n", "\\r": "\r", "\\t": "\t", '\\"': '"', "\\\\": "\\"}[t]
    return _UNESC.sub(rep, s)


def num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else round(f, 2)
    except ValueError:
        return v


def parse(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    docs = {}
    order = []
    marks = [(m.start(), m.group(1), m.group(2)) for m in DOC_RE.finditer(raw)]
    for i, (pos, cls, fid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(raw)
        docs[fid] = (cls, raw[pos:end])
        order.append(fid)
    return docs, order


def build(docs):
    gos = {}
    trs = {}
    for fid, (cls, body) in docs.items():
        if cls == "1":  # GameObject
            m = RE_NAME.search(body)
            gos[fid] = {
                "id": fid,
                "name": unescape(m.group(1)).strip("'\"").strip() if m else "?",
                "active": (RE_ACTIVE.search(body) or [None, "1"])[1] == "1",
                "tr": None,
            }
        elif cls in ("4", "224"):  # Transform / RectTransform
            go = RE_GO.search(body)
            if not go:
                continue
            info = {
                "id": fid,
                "go": go.group(1),
                "rect": cls == "224",
                "father": (RE_FATHER.search(body) or [None, "0"])[1],
                "children": [],
                "pos": None, "size": None, "amin": None, "amax": None,
                "pivot": None, "scale": None, "color": None, "text": None,
                "fontsize": None, "sprite": None,
            }
            ch = RE_CHILDREN.search(body)
            if ch:
                info["children"] = RE_CHILD_ID.findall(ch.group(1))
            def pair(rx):
                m = rx.search(body)
                return (num(m.group(1)), num(m.group(2))) if m else None
            info["pos"] = pair(RE_POS)
            info["size"] = pair(RE_SIZE)
            info["amin"] = pair(RE_AMIN)
            info["amax"] = pair(RE_AMAX)
            info["pivot"] = pair(RE_PIVOT)
            sc = RE_SCALE.search(body)
            if sc:
                info["scale"] = (num(sc.group(1)), num(sc.group(2)), num(sc.group(3)))
            trs[fid] = info
            if fid in gos or go.group(1) in gos:
                g = gos.get(go.group(1))
                if g:
                    g["tr"] = fid
    # visual components hang off the same GameObject; attach their data to the transform
    for fid, (cls, body) in docs.items():
        if cls != "114":
            continue
        go = RE_GO.search(body)
        if not go:
            continue
        trf = gos.get(go.group(1), {}).get("tr")
        if not trf or trf not in trs:
            continue
        t = trs[trf]
        col = RE_COLOR.search(body) or RE_FONTCOLOR.search(body)
        if col:
            t["color"] = tuple(round(float(col.group(i)), 3) for i in (1, 2, 3, 4))
        txt = RE_TEXT.search(body)
        if txt:
            t["text"] = unescape(txt.group(1).strip().strip("'\""))
        fs = RE_FONTSIZE.search(body)
        if fs:
            t["fontsize"] = num(fs.group(1))
        sp = RE_SPRITE.search(body)
        if sp and sp.group(1) != "0":
            t["sprite"] = sp.group(2)
    return gos, trs


def root_of(trs):
    for fid, t in trs.items():
        if t["father"] == "0":
            return fid
    # fall back: the transform whose father is not among known transforms
    for fid, t in trs.items():
        if t["father"] not in trs:
            return fid
    return next(iter(trs)) if trs else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--depth", type=int, default=99)
    ap.add_argument("--grep", default=None, help="only show branches whose name/text matches")
    ap.add_argument("--text", action="store_true", help="show TMP text and font size")
    ap.add_argument("--rect", action="store_true", help="show geometry (default on)")
    ap.add_argument("--flat", action="store_true", help="no indent, print path")
    a = ap.parse_args()

    docs, _ = parse(a.prefab)
    gos, trs = build(docs)
    print(f"# {a.prefab}: {len(gos)} GameObjects, {len(trs)} transforms")
    root = root_of(trs)
    if not root:
        print("no RectTransform found")
        return 1

    keep = None
    if a.grep:
        keep = set()
        # a node is kept if it or any descendant matches
        def walk(fid):
            t = trs[fid]
            g = gos.get(t["go"], {})
            hit = a.grep in g.get("name", "") or a.grep in (t.get("text") or "")
            child_hit = False
            for c in t["children"]:
                if c in trs and walk(c):
                    child_hit = True
            if hit or child_hit:
                keep.add(fid)
                return True
            return False
        walk(root)

    def label(fid):
        t = trs[fid]
        g = gos.get(t["go"], {})
        bits = [f"- {g.get('name', '?')}"]
        if not g.get("active", True):
            bits.append("[inactive]")
        if t["rect"]:
            def f(v):
                return "?" if v is None else (f"{v[0]:g},{v[1]:g}" if isinstance(v, tuple) else str(v))
            bits.append(f"pos=({f(t['pos'])}) size=({f(t['size'])})")
            if t["amin"] and t["amax"] and (t["amin"] != (0, 0) or t["amax"] != (0, 0)):
                bits.append(f"anchor=({f(t['amin'])})->({f(t['amax'])})")
            if t["pivot"] and t["pivot"] != (0.5, 0.5):
                bits.append(f"pivot=({f(t['pivot'])})")
            if t["scale"] and t["scale"] != (1, 1, 1):
                bits.append(f"scale=({f(t['scale'])})")
        if t["color"]:
            bits.append("color=" + ",".join(f"{v:g}" for v in t["color"]))
        if a.text and t["fontsize"]:
            bits.append(f"fs={t['fontsize']:g}")
        if a.text and t["text"]:
            txt = t["text"].replace("\n", "\\n")
            if len(txt) > 60:
                txt = txt[:57] + "..."
            bits.append(f'text="{txt}"')
        return "  ".join(bits)

    def walk_print(fid, depth):
        if keep is not None and fid not in keep:
            return
        print("  " * depth + label(fid))
        if depth >= a.depth:
            n = len([c for c in trs[fid]["children"] if c in trs])
            if n:
                print("  " * (depth + 1) + f"... {n} children")
            return
        for c in trs[fid]["children"]:
            if c in trs:
                walk_print(c, depth + 1)

    walk_print(root, 0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
