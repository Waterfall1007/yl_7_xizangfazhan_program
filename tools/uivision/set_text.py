"""Set a text node's rect, font size and font colour in a prefab, by absolute rect.

Coordinates are post-animation canvas pixels (top-left origin), the same frame the
design SVG uses — see prefab_final.py for why that matters.

Usage:
  python set_text.py PREFAB --node "三率指标/Text (Legacy)" --rect 2700.8,113.2,160,30 --fs 18
  python set_text.py PREFAB --node "..." --rect ... --fs 18 --color DAEDFE --dry-run
"""
import argparse
import re
import sys

from apply_rect import block_end, find, fmt, layout

RE_FS = re.compile(r"^(  m_fontSize|    m_FontSize): ([\d.eE+-]+)", re.M)
RE_COLOR = re.compile(
    r"^  m_(?:Font)?[Cc]olor: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", re.M)
RE_ALIGN = re.compile(r"^    m_Alignment: \d+", re.M)


def hexcol(s):
    s = s.lstrip("#")
    r, g, b = (int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return r, g, b


def yaml_escape(s):
    """UTF-8 -> double-quoted Unity YAML scalar (\\uXXXX for non-ASCII)."""
    out = []
    for c in s:
        if c == "\n":
            out.append("\\n")
        elif c == '"':
            out.append('\\"')
        elif c == "\\":
            out.append("\\\\")
        elif ord(c) < 128:
            out.append(c)
        else:
            out.append("\\u%04X" % ord(c))
    return "".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("prefab")
    ap.add_argument("--node", required=True)
    ap.add_argument("--rect", default=None)
    ap.add_argument("--fs", type=float, default=None)
    ap.add_argument("--color", default=None)
    ap.add_argument("--strip-blocks", action="store_true",
                    help="去掉 m_Text 末尾那行用 ▔ (U+2594) 拼的假下划线")
    ap.add_argument("--align", type=int, default=None,
                    help="m_Alignment：0..8（4=MiddleCenter 居中，3=MiddleLeft）")
    ap.add_argument("--text", default=None,
                    help="替换 m_Text（中文会自动转成 \\uXXXX，与工程内其它文本一致）")
    ap.add_argument("--canvas", default="3096x1204")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    cw, ch = (float(v) for v in a.canvas.lower().split("x"))
    docs, gos, trs, rows, root = layout(a.prefab, cw, ch)
    hits = find(rows, a.node)
    if len(hits) != 1:
        print(f"!! {a.node!r}: {len(hits)} matches")
        return 1
    fid = hits[0]
    r = rows[fid]
    go = trs[fid]["go"]

    raw = open(a.prefab, encoding="utf-8", errors="replace").read()
    tstart = raw.index(f"--- !u!224 &{fid}")
    tend = block_end(raw, tstart)
    block = raw[tstart:tend]
    print(f"~ {r['name']} @ ({r['rect'][0]:.1f},{ch - (r['rect'][1] + r['rect'][3]):.1f}) "
          f"{r['rect'][2]:.1f}x{r['rect'][3]:.1f}")

    if a.rect:
        tx, ty_top, tw_, th_ = (float(v) for v in a.rect.split(","))
        ty_min = ch - (ty_top + th_)
        pw, ph = r["parent_rect"][2], r["parent_rect"][3]
        amin, amax, piv = r["amin"], r["amax"], r["piv"]
        sd_x = tw_ - (amax[0] - amin[0]) * pw
        sd_y = th_ - (amax[1] - amin[1]) * ph
        px = r["parent_rect"][0] + amin[0] * pw
        py = r["parent_rect"][1] + amin[1] * ph
        pos_x = tx - px + sd_x * piv[0]
        pos_y = ty_min - py + sd_y * piv[1]
        new = re.sub(r"m_AnchoredPosition: \{x: [-\d.eE+]+, y: [-\d.eE+]+\}",
                     f"m_AnchoredPosition: {{x: {fmt(pos_x)}, y: {fmt(pos_y)}}}", block)
        new = re.sub(r"m_SizeDelta: \{x: [-\d.eE+]+, y: [-\d.eE+]+\}",
                     f"m_SizeDelta: {{x: {fmt(sd_x)}, y: {fmt(sd_y)}}}", new)
        print(f"    rect -> ({tx:g},{ty_top:g}) {tw_:g}x{th_:g}")
        block = new

    # text component hangs off the same GameObject
    comp = None
    for did, (cls, body) in docs.items():
        if cls != "114" or "m_FontSize" not in body:
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
        if m and m.group(1) == go:
            comp = did
            break
    if comp is None:
        print("!! no text component found")
        return 1

    cstart = raw.index(f"--- !u!114 &{comp}")
    cend = block_end(raw, cstart)
    cblock = raw[cstart:cend]
    if a.fs is not None:
        cblock, n = RE_FS.subn(lambda m: f"{m.group(1)}: {fmt(a.fs)}", cblock, count=1)
        print(f"    font size -> {fmt(a.fs)} ({n} replaced)")
    if a.color:
        rr, gg, bb = hexcol(a.color)
        cblock, n = RE_COLOR.subn(
            lambda m: f"  m_Color: {{r: {rr:.6f}, g: {gg:.6f}, b: {bb:.6f}, a: 1}}",
            cblock, count=1)
        print(f"    colour -> #{a.color.upper()} ({n} replaced)")
        if n == 0:
            print("!! 颜色没替换成功：确认这是 Legacy Text（m_Color 在两空格缩进处）")
    if a.strip_blocks:
        old = re.search(r"^  m_Text: \"(.*)\"$", cblock, re.M)
        cblock, n = re.subn(r"\\n(?:\\u2594)+", "", cblock, count=1)
        print(f"    ▔ 假下划线 -> 删除 ({n} 处)" + (f"，m_Text 变为 {old.group(1)!r}" if old and n else ""))
    if a.align is not None:
        cblock, n = RE_ALIGN.subn(f"    m_Alignment: {a.align}", cblock, count=1)
        print(f"    alignment -> {a.align} ({n} replaced)")
    if a.text is not None:
        escaped = yaml_escape(a.text)
        cblock, n = re.subn(r'^  m_Text: .*$', lambda m: f'  m_Text: "{escaped}"',
                            cblock, count=1, flags=re.M)
        print(f"    text -> {a.text!r} ({n} replaced)")

    if a.dry_run:
        print("(dry run)")
        return 0

    raw = raw[:cstart] + cblock + raw[cend:]
    # the transform block may sit before or after the component block in file order
    tstart = raw.index(f"--- !u!224 &{fid}")
    tend = block_end(raw, tstart)
    if a.rect:
        raw = raw[:tstart] + block + raw[tend:]
    open(a.prefab, "w", encoding="utf-8", newline="").write(raw)
    print(f"wrote {a.prefab}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
