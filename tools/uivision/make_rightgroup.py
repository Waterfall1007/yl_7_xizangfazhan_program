"""Build a right-aligned auto-width container for the data-box number group.

Why a layout group: the number is dynamic ("0" vs "3650.25"), so no fixed
anchoredPosition can keep it hugging the right edge. A HorizontalLayoutGroup with
childControlWidth plus a ContentSizeFitter measures the children and the group
pixels itself against its right anchor - the uGUI equivalent of CSS float:right.
"""
import re
import sys

sys.path.insert(0, "tools/uivision")
from prefab_tree import parse, build

P = r"Assets/UIPerfabs/首页perfab.prefab"
BOX = "7250116758333621132"
TM_GO, TM_RT, TM_HLG, TM_CSF = ("4872936171373882387", "4872936171373882396",
                                "4872936171373882397", "4872936171373882398")
BASE = 1886824999400000000

DOC = re.compile(r"^--- !u!(\d+) &(\d+).*$", re.M)


def main() -> int:
    docs, _ = parse(P)
    gos, trs = build(docs)
    kids = list(trs[BOX]["children"])
    if len(kids) != 3:
        raise SystemExit(f"BOX 子节点数 {len(kids)} != 3")
    dec, integer, unit = kids[0], kids[1], kids[2]
    print("子节点顺序:", [gos.get(trs[k]['go'], {}).get('name') for k in kids])

    src = open(P, encoding="utf-8").read()
    blocks = {m.group(2): (m.start(), None) for m in DOC.finditer(src)}
    marks = list(DOC.finditer(src))
    spans = {}
    for i, m in enumerate(marks):
        spans[m.group(2)] = (m.start(), marks[i + 1].start() if i + 1 < len(marks) else len(src))

    def block(fid):
        s, e = spans[fid]
        return src[s:e]

    def setline(text, key, val):
        pat = re.compile(rf"^(\s*{key}:).*$", re.M)
        if not pat.search(text):
            raise SystemExit(f"字段 {key} 不存在")
        return pat.sub(lambda m: f"{m.group(1)} {val}", text, count=1)

    NEW = {"GO": str(BASE + 1), "RT": str(BASE + 2), "HLG": str(BASE + 3), "CSF": str(BASE + 4)}
    for v in NEW.values():
        if f"&{v}" in src:
            raise SystemExit("fid 冲突 " + v)

    go_b = block(TM_GO)
    rt_b = block(TM_RT)
    hlg_b = block(TM_HLG)
    csf_b = block(TM_CSF)
    for k, old in (("GO", TM_GO), ("RT", TM_RT), ("HLG", TM_HLG), ("CSF", TM_CSF)):
        go_b = go_b.replace(old, NEW[k])
        rt_b = rt_b.replace(old, NEW[k])
        hlg_b = hlg_b.replace(old, NEW[k])
        csf_b = csf_b.replace(old, NEW[k])

    # GO：名字 + 组件清单（只要 RT / HLG / CSF）
    go_b = re.sub(r"(m_Name: ).*", r'\1"数据组"', go_b, count=1)
    comp = ("m_Component:\n"
            f"  - component: {{fileID: {NEW['RT']}}}\n"
            f"  - component: {{fileID: {NEW['HLG']}}}\n"
            f"  - component: {{fileID: {NEW['CSF']}}}")
    go_b = re.sub(r"m_Component:\n(?:  - component: \{fileID: -?\d+\}\n)+", comp + "\n", go_b, count=1)
    if NEW["HLG"] not in go_b:
        raise SystemExit("组件清单替换失败")

    # RT：父节点 = BOX，锚点右下，子节点 = 三个文本
    ch = "".join(f"  - {{fileID: {k}}}\n" for k in (integer, dec, unit))
    rt_b = re.sub(r"m_Children:\n(?:  - \{fileID: -?\d+\}\n)*", "m_Children:\n" + ch, rt_b, count=1)
    rt_b = setline(rt_b, "m_Father", "{fileID: " + BOX + "}")
    rt_b = setline(rt_b, "m_AnchorMin", "{x: 1, y: 0.5}")
    rt_b = setline(rt_b, "m_AnchorMax", "{x: 1, y: 0.5}")
    rt_b = setline(rt_b, "m_Pivot", "{x: 1, y: 0.5}")
    rt_b = setline(rt_b, "m_AnchoredPosition", "{x: -15, y: 0}")
    rt_b = setline(rt_b, "m_SizeDelta", "{x: 0, y: 50}")

    # HLG：内容宽度驱动、整组靠右
    hlg_b = setline(hlg_b, "m_Spacing", "4")
    hlg_b = setline(hlg_b, "m_ChildAlignment", "5")
    hlg_b = setline(hlg_b, "m_ChildControlWidth", "1")
    hlg_b = setline(hlg_b, "m_ChildControlHeight", "1")
    hlg_b = setline(hlg_b, "m_ChildForceExpandWidth", "0")
    hlg_b = setline(hlg_b, "m_ChildForceExpandHeight", "0")

    # CSF：宽度 = 首选宽度
    csf_b = setline(csf_b, "m_HorizontalFit", "2")
    csf_b = setline(csf_b, "m_VerticalFit", "0")

    clone = go_b + rt_b + hlg_b + csf_b

    # BOX 的 m_Children 换成只有容器
    s, e = spans[BOX]
    body = src[s:e]
    body = re.sub(r"m_Children:\n(?:  - \{fileID: -?\d+\}\n)*",
                  f"m_Children:\n  - {{fileID: {NEW['RT']}}}\n", body, count=1)
    if NEW["RT"] not in body:
        raise SystemExit("BOX 子节点替换失败")
    src = src[:s] + body + src[e:]

    # 三个文本：改父节点 + 锚点居中 + 左对齐（LayoutGroup 控宽）
    for fid in (integer, dec, unit):
        spans2 = {}
        marks2 = list(DOC.finditer(src))
        for i, m in enumerate(marks2):
            spans2[m.group(2)] = (m.start(), marks2[i + 1].start() if i + 1 < len(marks2) else len(src))
        s, e = spans2[fid]
        b = src[s:e]
        b = re.sub(r"m_Father: \{fileID: -?\d+\}", f"m_Father: {{fileID: {NEW['RT']}}}", b, count=1)
        b = setline(b, "m_AnchorMin", "{x: 0.5, y: 0.5}")
        b = setline(b, "m_AnchorMax", "{x: 0.5, y: 0.5}")
        b = setline(b, "m_Pivot", "{x: 0.5, y: 0.5}")
        b = setline(b, "m_AnchoredPosition", "{x: 0, y: 0}")
        src = src[:s] + b + src[e:]

    if not src.endswith("\n"):
        src += "\n"
    src += clone
    open(P, "w", encoding="utf-8", newline="\n").write(src)
    print(f"数据组 容器创建完成  GO={NEW['GO']} RT={NEW['RT']} HLG={NEW['HLG']} CSF={NEW['CSF']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
