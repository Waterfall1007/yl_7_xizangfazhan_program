"""Dump one subtree with full component detail, read straight from the YAML.

Usage: python _probe_subtree.py PREFAB ROOT_NAME [--depth N] [--refs]

Rects and hierarchy come from apply_rect.layout (post-animation, top-left origin).
Components come from the raw documents, so sprites, texts and every MonoBehaviour
reference are shown. Object references are resolved to a node name when they point
inside the same prefab, otherwise printed as fileID.
"""
import json
import os
import re
import sys

from apply_rect import layout

HERE = os.path.dirname(os.path.abspath(__file__))
GUID_INDEX = os.path.join(HERE, "out", "guid_index.json")

with open(GUID_INDEX, encoding="utf-8-sig") as fh:
    IDX = {k.lower(): v for k, v in json.load(fh).items()}

DOC_RE = re.compile(r"--- !u!(\d+) &(-?\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)", re.S)

IMAGE_GUID = "fe87c0e1cc204ed48ad3b37840f39efc"
TEXT_GUID = "5f7201a12d95ffc409449d95f23cf332"


def unescape(text):
    if "\\u" not in text:
        return text
    try:
        return text.encode("utf-8").decode("unicode_escape")
    except Exception:
        return text


def asset(guid):
    if not guid:
        return "None"
    return IDX.get(guid.lower(), f"guid:{guid}")


def parse_raw(path):
    raw = open(path, encoding="utf-8", errors="replace").read()
    out = {}
    for m in DOC_RE.finditer(raw):
        out[m.group(2)] = (int(m.group(1)), m.group(3))
    return out


def comps_by_go(raw_docs):
    """{go fileID: [(class, fileID, body), ...]} for every component document."""
    out = {}
    for fid, (cls, body) in raw_docs.items():
        if cls in (1, 4, 224):
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if not m:
            continue
        out.setdefault(m.group(1), []).append((cls, fid, body))
    return out


def main():
    prefab = sys.argv[1]
    root_name = sys.argv[2]
    depth_max = 99
    if "--depth" in sys.argv:
        depth_max = int(sys.argv[sys.argv.index("--depth") + 1])
    show_refs = "--refs" in sys.argv

    raw_docs = parse_raw(prefab)
    comps = comps_by_go(raw_docs)
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    name_by_fid = {fid: r["name"] for fid, r in rows.items()}
    # every object fileID -> node name, for reference resolution
    fid_name = {}
    for fid in rows:
        fid_name[fid] = rows[fid]["name"]
        t = trs.get(fid) or {}
        if t.get("go"):
            fid_name[t["go"]] = rows[fid]["name"]
            for comp in gos.get(t["go"], {}).get("comps", []):
                fid_name[comp] = rows[fid]["name"] + " (comp)"

    target = next((f for f, r in rows.items() if r["name"] == root_name), None)
    if target is None:
        print(f"no node named {root_name!r}")
        return 1

    def walk(fid, depth):
        if depth > depth_max:
            return
        r = rows[fid]
        t = trs[fid]
        go_fid = t["go"]
        _, go_body = raw_docs.get(go_fid, (1, ""))
        active = re.search(r"m_IsActive: (\d)", go_body)
        x, y, w, h = r["rect"]
        top = 1204 - (y + h)
        print(f"{'  ' * depth}{r['name']}  tr={fid} go={go_fid} "
              f"active={active.group(1) if active else '?'} "
              f"rect=({x:.1f},{top:.1f},{w:.1f},{h:.1f}) "
              f"a=({r['amin'][0]:g},{r['amin'][1]:g})->({r['amax'][0]:g},{r['amax'][1]:g}) "
              f"piv=({r['piv'][0]:g},{r['piv'][1]:g}) "
              f"pos=({r['pos'][0]:g},{r['pos'][1]:g}) sd=({r['sd'][0]:g},{r['sd'][1]:g})")
        for cls, comp_fid, body in comps.get(go_fid, []):
            if cls == 222:  # CanvasRenderer, nothing of interest
                continue
            sg = re.search(r"m_Script: \{fileID: \d+, guid: (\w+)", body)
            sguid = sg.group(1) if sg else ""
            if sguid == IMAGE_GUID:
                sp = re.search(r"m_Sprite: \{fileID: (-?\d+)(?:, guid: (\w+))?", body)
                col = re.search(r"m_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", body)
                typ = re.search(r"m_Type: (\d)", body)
                rc = re.search(r"m_RaycastTarget: (\d)", body)
                print(f"{'  ' * depth}   Image {comp_fid} sprite={asset(sp.group(2) if sp else None)} "
                      f"color={col.groups() if col else '?'} type={typ.group(1) if typ else '?'} "
                      f"raycast={rc.group(1) if rc else '?'}")
            elif sguid == TEXT_GUID:
                txt = re.search(r"m_Text: (.*)", body)
                fs = re.search(r"m_FontSize: ([\d.]+)", body)
                al = re.search(r"m_Alignment: (\d)", body)
                col = re.search(r"m_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", body)
                text = unescape(txt.group(1)).strip().strip('"') if txt else ""
                print(f"{'  ' * depth}   Text {comp_fid} {text!r} "
                      f"fs={fs.group(1) if fs else '?'} align={al.group(1) if al else '?'} "
                      f"color={col.groups() if col else '?'}")
            elif cls == 114:
                script = asset(sguid) if sguid else "?"
                print(f"{'  ' * depth}   Mono {comp_fid} {script}")
                for line in body.splitlines():
                    line = line.strip()
                    m = re.match(r"^(\w+): \{fileID: (-?\d+)\}$", line)
                    if m and show_refs:
                        ref = m.group(2)
                        print(f"{'  ' * depth}      {m.group(1)} = {ref} "
                              f"({fid_name.get(ref, 'None' if ref == '0' else 'external')})")
                    elif re.match(r"^(\w+): [^\{]", line) and not line.startswith("m_"):
                        print(f"{'  ' * depth}      {line}")
            else:
                print(f"{'  ' * depth}   class {cls} {comp_fid}")
        for child in t["children"]:
            if child in trs:
                walk(child, depth + 1)

    walk(target, 0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
