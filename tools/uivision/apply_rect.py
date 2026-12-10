"""Print / rewrite absolute rects of prefab nodes, in post-animation canvas space.

Two jobs:
  * list  — show a node's subtree with the absolute rect it ends up at on screen
            (after the DOTween slide-in), which is the frame the design SVG is in.
  * set   — rewrite m_AnchoredPosition / m_SizeDelta so the node lands exactly on a
            requested absolute rect. The anchors and pivot are left untouched, so
            stretched nodes stay stretched; the maths inverts prefab_final's model.

Usage:
  python apply_rect.py PREFAB --list "三率指标"
  python apply_rect.py PREFAB --set "Left/bg/矿体列表/DeviceList" --rect 457,115,226,531
  python apply_rect.py PREFAB --set "..." --rect ... --set "..." --rect ... --dry-run

Note: all --set rects are solved against the tree as it is *before* this run, so if a
parent and its child are both edited, the child's solution uses the parent's old rect.
Edit the parent first, then re-run the child (second pass), or pass them in two calls.
"""
import argparse
import re
import sys

from prefab_tree import build, parse, root_of
from prefab_final import final_pos, tweens

CANVAS = (0.0, 0.0, 3096.0, 1204.0)


def fmt(v):
    if abs(v - round(v)) < 1e-4:
        return str(int(round(v)))
    s = f"{v:.6f}".rstrip("0").rstrip(".")
    return s


def block_end(raw, start):
    """End offset of the YAML doc starting at `start`; len(raw) for the last doc.

    Cloned nodes get appended at the end of the file, so the last block has no
    following `--- !u!` marker and plain str.index would raise.
    """
    nxt = raw.find("--- !u!", start + 10)
    return len(raw) if nxt < 0 else nxt


def layout(path, cw, ch):
    """Return {fid: row} plus name->fid index and parent map, post-animation."""
    docs, _ = parse(path)
    gos, trs = build(docs)
    root = root_of(trs)
    tw = tweens(docs, gos, trs)
    rows = {}
    parent = {}

    def walk(fid, prect, ppiv):
        t = trs[fid]
        g = gos.get(t["go"], {})
        px, py, pw, ph = prect
        ppivx, ppivy = ppiv
        amin = t["amin"] or (0, 0)
        amax = t["amax"] or (0, 0)
        pos = t["pos"] or (0, 0)
        sd = t["size"] or (0, 0)
        piv = t["pivot"] or (0.5, 0.5)
        if fid in tw:
            pos = final_pos(t, tw[fid], pw, ph, ppivx, ppivy)
        w = (amax[0] - amin[0]) * pw + sd[0]
        h = (amax[1] - amin[1]) * ph + sd[1]
        xmin = px + amin[0] * pw + pos[0] - sd[0] * piv[0]
        ymin = py + amin[1] * ph + pos[1] - sd[1] * piv[1]
        rows[fid] = dict(
            fid=fid, name=g.get("name", "?"), text=t.get("text") or "",
            amin=amin, amax=amax, piv=piv, pos=pos, sd=sd,
            rect=(xmin, ymin, w, h), parent=parent.get(fid),
            parent_rect=prect, parent_piv=ppiv, children=t["children"],
            depth=0, anim=fid in tw,
        )
        for c in t["children"]:
            if c in trs:
                parent[c] = fid
                walk(c, (xmin, ymin, w, h), piv)

    walk(root, CANVAS, (0.5, 0.5))
    return docs, gos, trs, rows, root


def find(rows, spec):
    """Resolve a node by name path ("a/b/c"), plain name, unique substring, or fileID.

    Name paths are ambiguous when siblings share a name (one module here has four
    nodes called `Image (1)`), so a numeric spec is taken as an exact RectTransform
    fileID and skips the name lookup entirely. `--list` prints the fileID of every row.
    """
    if spec.isdigit() and spec in rows:
        return [spec]
    byname = {}
    for fid, r in rows.items():
        byname.setdefault(r["name"], []).append(fid)

    def path_of(fid):
        parts = []
        cur = fid
        while cur is not None and cur in rows:
            parts.append(rows[cur]["name"])
            cur = rows[cur]["parent"]
        return "/".join(reversed(parts))

    if "/" in spec:
        hits = [f for f in rows if path_of(f) == spec or path_of(f).endswith("/" + spec)]
        return hits
    if spec in byname:
        return byname[spec]
    return [f for f in rows if spec in rows[f]["name"] or spec in rows[f]["text"]]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--list", default=None)
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--rect", action="append", default=[])
    ap.add_argument("--active", action="append", default=[], metavar="NODE=0|1",
                    help="toggle m_IsActive on a node's GameObject, e.g. --active 123=0")
    ap.add_argument("--canvas", default="3096x1204")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--out", default=None, help="write result here instead of in place")
    a = ap.parse_args()

    cw, ch = (float(v) for v in a.canvas.lower().split("x"))
    docs, gos, trs, rows, root = layout(a.prefab, cw, ch)

    def show(spec, only_subtree=True):
        hits = find(rows, spec)
        if len(hits) != 1:
            print(f"!! {spec!r}: {len(hits)} matches: "
                  + ", ".join(f"{rows[f]['name']}@{rows[f]['rect'][0]:.0f}" for f in hits[:6]))
            return
        base = hits[0]
        stack = [base]
        while stack:
            fid = stack.pop(0)
            r = rows[fid]
            x, ymin, w, h = r["rect"]
            ytop = ch - (ymin + h)
            print(f"{x:>8.1f} {ytop:>7.1f} {w:>7.1f} {h:>6.1f}  "
                  f"a={r['amin']}->{r['amax']} piv={r['piv']}  "
                  f"{(r['text'][:24] if r['text'] else '<' + r['name'] + '>')}"
                  f"  #{fid}"
                  + ("  [tween]" if r["anim"] else ""))
            for c in r["children"]:
                if c in rows:
                    stack.insert(0, c)

    if a.list:
        show(a.list)

    if a.set or a.active:
        edits = {}
        for spec, rect in (zip(a.set, a.rect) if a.set else []):
            hits = find(rows, spec)
            if len(hits) != 1:
                print(f"!! {spec!r}: {len(hits)} matches, refusing to guess")
                return 1
            fid = hits[0]
            r = rows[fid]
            tx, ty_top, tw_, th_ = (float(v) for v in rect.split(","))
            ty_min = ch - (ty_top + th_)
            pw, ph = r["parent_rect"][2], r["parent_rect"][3]
            amin, amax, piv = r["amin"], r["amax"], r["piv"]
            sd_x = tw_ - (amax[0] - amin[0]) * pw
            sd_y = th_ - (amax[1] - amin[1]) * ph
            px = r["parent_rect"][0] + amin[0] * pw
            py = r["parent_rect"][1] + amin[1] * ph
            pos_x = tx - px + sd_x * piv[0]
            pos_y = ty_min - py + sd_y * piv[1]
            edits[fid] = (round(pos_x, 4), round(pos_y, 4), round(sd_x, 4), round(sd_y, 4))
            old = trs[fid]
            print(f"~ {r['name']:<12} old rect=({r['rect'][0]:.1f},{ch - (r['rect'][1] + r['rect'][3]):.1f}) "
                  f"{r['rect'][2]:.1f}x{r['rect'][3]:.1f}  ->  new=({tx:g},{ty_top:g}) {tw_:g}x{th_:g}")
            print(f"    pos {old['pos']} -> ({fmt(pos_x)}, {fmt(pos_y)})   "
                  f"sizeDelta {old['size']} -> ({fmt(sd_x)}, {fmt(sd_y)})")

        if a.dry_run:
            print("(dry run, nothing written)")
            return 0

        raw = open(a.prefab, encoding="utf-8", errors="replace").read()
        for fid, (px_, py_, sx_, sy_) in edits.items():
            start = raw.index(f"--- !u!224 &{fid}")
            end = block_end(raw, start)
            block = raw[start:end]
            new = re.sub(r"m_AnchoredPosition: \{x: [-\d.eE+]+, y: [-\d.eE+]+\}",
                         f"m_AnchoredPosition: {{x: {fmt(px_)}, y: {fmt(py_)}}}", block)
            new = re.sub(r"m_SizeDelta: \{x: [-\d.eE+]+, y: [-\d.eE+]+\}",
                         f"m_SizeDelta: {{x: {fmt(sx_)}, y: {fmt(sy_)}}}", new)
            if new == block:
                print(f"    (unchanged, skipped)")
                continue
            raw = raw[:start] + new + raw[end:]
        for spec in a.active:
            node, _, flag = spec.partition("=")
            hits = find(rows, node.strip())
            if len(hits) != 1:
                print(f"!! --active {node!r}: {len(hits)} matches")
                return 1
            go = trs[hits[0]]["go"]
            start = raw.index(f"--- !u!1 &{go}")
            end = block_end(raw, start)
            block = raw[start:end]
            new = re.sub(r"^  m_IsActive: \d", f"  m_IsActive: {flag.strip()}", block, count=1, flags=re.M)
            if new == block:
                print(f"    --active {node}: 已经是 {flag.strip()}，跳过")
                continue
            print(f"~ {rows[hits[0]]['name']}: m_IsActive -> {flag.strip()}")
            raw = raw[:start] + new + raw[end:]
        target = a.out or a.prefab
        open(target, "w", encoding="utf-8", newline="").write(raw)
        print(f"wrote {target} ({len(edits)} nodes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
