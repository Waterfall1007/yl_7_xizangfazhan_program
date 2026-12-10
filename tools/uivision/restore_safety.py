"""Restore the 安全运行天数 module to the design (fonts, colours, padding).

Texts live under 安全天数/安全天数/GameObject, and 3650 / 已安全生产 / 天 are children of
the logo Image (3) - so geometry is computed as an offset from the module's 面板底 frame.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from prefab_tree import parse, build

P = r"Assets/UIPerfabs/首页perfab.prefab"
CW, CH = 3096, 1204
WHITE = "{r: 1, g: 1, b: 1, a: 1}"
FRAME_NAME = "面板底_安全运行天数"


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
            nb, n = re.subn(pat, lambda mm: rep, body, count=1)
            if n != 1:
                raise SystemExit(f"[FAIL] {label}")
            open(P, "w", encoding="utf-8", newline="\n").write(src[:s] + nb + src[e:])
            return
    raise SystemExit(f"fid {fid} 不存在")


def text_comp(d, t, rt):
    go = t[rt]["go"]
    for f, (cls, b) in d.items():
        if cls != "114":
            continue
        m = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", b)
        if m and m.group(1) == go and "m_FontSize" in b:
            return f
    return None


# 目标：相对框的 左边 / 垂直中心 / 字号
TARGETS = {
    "安全运行天数": (38.6, -19.20, 17),
    "已安全生产": (174.1, 56.15, 17),
    "3650":       (182.5, 108.50, 46),
    "天":         (349.3, 120.25, 20),
}


def main() -> int:
    d, g, t = load()
    frame = next(f for f, tt in t.items()
                 if (g.get(tt["go"], {}).get("name") or "").startswith(FRAME_NAME))
    fx, fy, fw, fh = ic(t, frame)
    print(f"框 ({fx:.1f},{fy:.1f}) {fw}x{fh}")

    for key, (relL, relCy, fs) in TARGETS.items():
        d, g, t = load()
        rt = next((f for f, tt in t.items()
                   if (tt.get("text") or "").strip('"') == key), None)
        if rt is None:
            print(f"!! 未找到文本 {key}")
            continue
        comp = text_comp(d, t, rt)
        x, y, w, h = ic(t, rt)
        pos = t[rt]["pos"]
        nx = round(pos[0] + ((fx + relL) - x), 2)
        ny = round(pos[1] - ((fy + relCy) - (y + h / 2)), 2)
        apply(rt, r"m_AnchoredPosition: \{x: [-\d.]+, y: [-\d.]+\}",
              f"m_AnchoredPosition: {{x: {nx:g}, y: {ny:g}}}", f"{key} pos")
        apply(comp, r"m_FontSize: -?\d+", f"m_FontSize: {fs}", f"{key} 字号")
        apply(comp, r"m_Color: \{[^}]*\}", f"m_Color: {WHITE}", f"{key} 颜色")
        apply(comp, r"m_Alignment: \d+", "m_Alignment: 3", f"{key} 对齐")
        print(f"  {key:8s} 字号={fs} 左={relL} 中心={relCy} 白色 左对齐")
    return 0


if __name__ == "__main__":
    sys.exit(main())
