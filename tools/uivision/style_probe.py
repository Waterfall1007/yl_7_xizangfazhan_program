"""Inspect the text-bearing components of a prefab: font, size, alignment, colour.

Legacy `UnityEngine.UI.Text` in this project serialises `m_Text` plus an
`m_FontData` block (m_Font / m_FontSize / m_Alignment / m_FontStyle), which is why
font metrics are invisible to a naive `m_text:` grep.

Usage:
  python style_probe.py PREFAB [--match 三率] [--font-guids]
"""
import argparse
import json
import os
import re
import sys

from prefab_tree import build, parse, unescape

RE_TEXT = re.compile(r"^  m_[Tt]ext: (.*)$", re.M)
RE_FS = re.compile(r"^(?:  m_fontSize|    m_FontSize): ([\d.eE+-]+)", re.M)
RE_ALIGN = re.compile(r"^    m_Alignment: (\d+)", re.M)
RE_FONT = re.compile(r"^    m_Font: \{fileID: -?\d+, guid: (\w+)", re.M)
RE_COLOR = re.compile(
    r"^  m_(?:Font)?[Cc]olor: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", re.M)
RE_GO = re.compile(r"m_GameObject: \{fileID: (-?\d+)\}")
ALIGN = {0: "UL", 1: "UC", 2: "UR", 3: "ML", 4: "MC", 5: "MR", 6: "LL", 7: "LC", 8: "LR"}


def guidmap(assets="Assets", cache="tools/uivision/out/_guidmap.json"):
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    m = {}
    for root, _, files in os.walk(assets):
        for fn in files:
            if not fn.endswith(".meta"):
                continue
            p = os.path.join(root, fn)
            try:
                head = open(p, encoding="utf-8", errors="replace").read(400)
            except OSError:
                continue
            g = re.search(r"guid: (\w+)", head)
            if g:
                m[g.group(1)] = p[:-5]
    json.dump(m, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    return m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--match", default=None)
    ap.add_argument("--font-guids", action="store_true")
    a = ap.parse_args()

    docs, _ = parse(a.prefab)
    gos, trs = build(docs)
    gm = guidmap() if a.font_guids else {}

    rows = []
    for fid, (cls, body) in docs.items():
        if cls != "114":
            continue
        m = RE_TEXT.search(body)
        if not m:
            continue
        txt = unescape(m.group(1).strip().strip('"').strip("'")).strip()
        if a.match and a.match not in txt:
            continue
        go = RE_GO.search(body)
        tr = gos.get(go.group(1), {}).get("tr") if go else None
        t = trs.get(tr, {})
        fs = RE_FS.search(body)
        al = RE_ALIGN.search(body)
        fn = RE_FONT.search(body)
        col = RE_COLOR.search(body)
        rows.append(dict(
            text=txt.replace("\n", "\\n"), fs=int(float(fs.group(1))) if fs else None,
            align=ALIGN.get(int(al.group(1)), "?") if al else "?",
            font=os.path.basename(gm.get(fn.group(1), fn.group(1))) if fn else "-",
            color=("#%02X%02X%02X" % tuple(round(float(col.group(i)) * 255) for i in (1, 2, 3))) if col else "",
        ))

    print(f"# {a.prefab}: {len(rows)} text components")
    print(f"{'fs':>4} {'al':>3}  {'colour':>8}  {'font':<22} text")
    for r in sorted(rows, key=lambda r: -(r["fs"] or 0)):
        print(f"{r['fs'] if r['fs'] is not None else '?':>4} {r['align']:>3}  {r['color']:>8}  {r['font'][:22]:<22} {r['text'][:40]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
