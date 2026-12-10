"""Restore the two 开采完成情况 modules to the design: labels, values, units, fonts, colours.

Classification is by content and font size rather than by node name, because the
prefab reuses generic names (Text (Legacy) (2) ...) and their order varies per module.

Geometry is expressed as an offset from each module's own 面板底 frame, since the
panels sit at prefab-authored positions that differ from the design canvas.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from prefab_tree import parse, build

P = r"Assets/UIPerfabs/首页perfab.prefab"
CW, CH = 3096, 1204

CYAN = "{r: 0.1647, g: 0.9451, b: 1, a: 1}"
ORANGE = "{r: 1, g: 0.7647, b: 0.3255, a: 1}"
WHITE = "{r: 1, g: 1, b: 1, a: 1}"
LABEL = "{r: 0.8549, g: 0.9294, b: 0.9961, a: 1}"

MODULES = ["开采完成情况（当月）", "开采完成情况（当年）"]


def load():
    d, _ = parse(P)
    g, t = build(d)
    return d, g, t


def ru(t, fid, depth=0):
    tt = t[fid]
    f = tt["father"]
    if f == "0" or f not in t or depth > 20:
        px, py, pw, ph = 0.0, 0.0, float(CW), float(CH)
    else:
        px, py, pw, ph = ru(t, f, depth + 1)
    amin, amax = tt["amin"], tt["amax"]
    pos, size, piv = tt["pos"], tt["size"], tt["pivot"]
    w = (amax[0] - amin[0]) * pw + size[0]
    h = (amax[1] - amin[1]) * ph + size[1]
    return (px + amin[0] * pw + pos[0] - size[0] * piv[0],
            py + amin[1] * ph + pos[1] - size[1] * piv[1], w, h)


def ic(t, fid):
    x, y, w, h = ru(t, fid)
    return (x, CH - (y + h), w, h)


def apply(fid, pat, rep, label):
    src = open(P, encoding="utf-8").read()
    DOC = re.compile(r"^--- !u!(\d+) &(\d+).*$", re.M)
    ms = list(DOC.finditer(src))
    for i, m in enumerate(ms):
        if m.group(2) == str(fid):
            s, e = m.start(), (ms[i + 1].start() if i + 1 < len(ms) else len(src))
            body = src[s:e]
            nb, n = re.subn(pat, lambda m: rep, body, count=1)
            if n != 1:
                raise SystemExit(f"[FAIL] {label} (fid {fid})")
            open(P, "w", encoding="utf-8", newline="\n").write(src[:s] + nb + src[e:])
            return
    raise SystemExit(f"fid {fid} 不存在")


def children_of(t, root):
    out, stack = [], [root]
    while stack:
        cur = stack.pop()
        for c in t[cur]["children"]:
            if c in t:
                out.append(c)
                stack.append(c)
    return out


def text_info(d, t, rt):
    """返回 (Text组件fid, 字号, 已解码的文本)。文本取自解析器(t)，避免读到转义后的 \\uXXXX。"""
    go = t[rt]["go"]
    for f, (cls, b) in d.items():
        if cls != "114":
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
        if m and m.group(1) == go and "m_FontSize" in b:
            fs = re.search(r"m_FontSize: (-?\d+)", b)
            return f, int(fs.group(1)) if fs else -1, (t[rt].get("text") or "")
    return None, -1, ""


def main() -> int:
    for mod in MODULES:
        d, g, t = load()
        root = next((f for f, tt in t.items()
                     if g.get(tt["go"], {}).get("name") == mod), None)
        if root is None:
            print(f"!! 未找到 {mod}")
            continue
        frame = next((f for f in t[root]["children"]
                      if (g.get(t[f]["go"], {}).get("name") or "").startswith("面板底_")), None)
        fx, fy, fw, fh = ic(t, frame)
        print(f"\n=== {mod}  框 ({fx:.1f},{fy:.1f}) {fw}x{fh} ===")

        jobs = []          # (rt, kind, key, disp)
        for rt in children_of(t, root):
            comp, fs, txt = text_info(d, t, rt)
            if comp is None:
                continue
            key = txt.strip('"')
            if key in ("万吨", "吨"):
                jobs.append((rt, comp, "unit", key))
            elif key.isdigit():
                jobs.append((rt, comp, "value", key))
            elif key in ("月产量", "年产量", "计划量", "生产量", "较上月", "较上年"):
                jobs.append((rt, comp, "label", key))

        # 标签
        for rt, comp, kind, key in jobs:
            if kind != "label":
                continue
            rel = (25.6, 27.85) if key in ("月产量", "年产量") else \
                  {"计划量": (198.6, 81.10), "生产量": (198.5, 125.25),
                   "较上月": (198.5, 165.10), "较上年": (198.5, 165.10)}[key]
            col = WHITE if key in ("月产量", "年产量") else LABEL
            d, g, t = load()
            x, y, w, h = ic(t, rt)
            pos = t[rt]["pos"]
            nx = round(pos[0] + (fx + rel[0] - x), 2)
            ny = round(pos[1] - ((fy + rel[1]) - (y + h / 2)), 2)
            apply(rt, r"m_AnchoredPosition: \{x: [-\d.]+, y: [-\d.]+\}",
                  f"m_AnchoredPosition: {{x: {nx:g}, y: {ny:g}}}", f"{key} pos")
            apply(comp, r"m_FontSize: -?\d+", "m_FontSize: 13", f"{key} 字号")
            apply(comp, r"m_Color: \{[^}]*\}", f"m_Color: {col}", f"{key} 颜色")
            apply(comp, r"m_Alignment: \d+", "m_Alignment: 3", f"{key} 对齐")
            print(f"  标签 {key:6s} 字号13 左={rel[0]} 色={'白' if col==WHITE else '#DAEDFE'}")

        # 数值 + 单位（按行配对：数值与其后最近的单位）
        order = ["计划量", "生产量", "较上年"]
        colors = {"计划量": CYAN, "生产量": ORANGE, "较上年": WHITE, "较上月": WHITE}
        rows = [(rt, comp, key) for rt, comp, kind, key in jobs if kind == "value"]
        rows.sort(key=lambda r: ic(t, r[0])[1])
        units = [(rt, comp, key) for rt, comp, kind, key in jobs if kind == "unit"]
        units.sort(key=lambda u: ic(t, u[0])[1])
        for i, (rt, comp, key) in enumerate(rows[:3]):
            col = [CYAN, ORANGE, WHITE][i]
            d, g, t = load()
            x, y, w, h = ic(t, rt)
            pos = t[rt]["pos"]
            nx = round(pos[0] + (fx + 277.7 - x), 2)
            ny = round(pos[1] - ((fy + [81.25, 123.25, 165.25][i]) - (y + h / 2)), 2)
            apply(rt, r"m_AnchoredPosition: \{x: [-\d.]+, y: [-\d.]+\}",
                  f"m_AnchoredPosition: {{x: {nx:g}, y: {ny:g}}}", f"值{key} pos")
            apply(comp, r"m_FontSize: -?\d+", "m_FontSize: 19", f"值{key} 字号")
            apply(comp, r"m_Color: \{[^}]*\}", f"m_Color: {col}", f"值{key} 颜色")
            apply(comp, r"m_Alignment: \d+", "m_Alignment: 3", f"值{key} 对齐")
            print(f"  数值 {key:6s} 字号19 左=277.7 色={['青','橙','白'][i]}")
            if i < len(units):
                urt, ucomp, ukey = units[i]
                d, g, t = load()
                ux, uy, uw, uh = ic(t, urt)
                upos = t[urt]["pos"]
                unx = round(upos[0] + (fx + 316.7 - ux), 2)
                uny = round(upos[1] - ((fy + [81.25, 123.25, 165.25][i]) - (uy + uh / 2)), 2)
                apply(urt, r"m_AnchoredPosition: \{x: [-\d.]+, y: [-\d.]+\}",
                      f"m_AnchoredPosition: {{x: {unx:g}, y: {uny:g}}}", f"单位{ukey} pos")
                apply(ucomp, r"m_FontSize: -?\d+", "m_FontSize: 19", f"单位{ukey} 字号")
                apply(ucomp, r"m_Color: \{[^}]*\}", f"m_Color: {col}", f"单位{ukey} 颜色")
                apply(ucomp, r"m_Alignment: \d+", "m_Alignment: 3", f"单位{ukey} 对齐")
                apply(ucomp, r"m_Text: .*", r'm_Text: "\u4E07\u5428"', f"单位{ukey} 文案")
                apply(t[urt]["go"], r"m_IsActive: 0", "m_IsActive: 1", f"单位{ukey} 启用")
                print(f"     + 单位 {ukey} -> 万吨，字号19，同色，左=316.7")
    return 0


if __name__ == "__main__":
    sys.exit(main())
