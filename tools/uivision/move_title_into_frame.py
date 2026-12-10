"""Restore the location list baseline, then move the title inside the frame image.

Structural intent: 框体背景图 should contain both the title and the scrolling button area.
The title becomes a sibling of `list` inside `Image (1)`, so it is clipped by nothing and
never scrolls, while keeping the same on-screen position (relative to the frame's top-left).
"""
import re
import shutil
import sys

sys.path.insert(0, "tools/uivision")
from prefab_tree import parse, build

CUR = r"Assets/UIPerfabs/首页perfab.prefab"
BASELINE = r"tools/uivision/backup/首页perfab.norectmask-20261130-141248.prefab.bak"
TITLE = "4190530896305816798"          # Button (Legacy) 标题
LIST = "3630119404334603157"

DOC = re.compile(r"^--- !u!(\d+) &(\d+).*$", re.M)


def main() -> int:
    shutil.copyfile(BASELINE, CUR)
    print("已回退到基准版本 14:12:48")

    for _ in range(2):                  # 两趟：改子列表 + 改父指针
        docs, _ = parse(CUR)
        gos, trs = build(docs)
        frame = trs[LIST]["father"]                       # 框体 Image (1)
        old_parent = trs[TITLE]["father"]                 # 分区查看
        src = open(CUR, encoding="utf-8").read()

        def span(fid):
            ms = list(DOC.finditer(src))
            for i, m in enumerate(ms):
                if m.group(2) == str(fid):
                    return m.start(), (ms[i + 1].start() if i + 1 < len(ms) else len(src))
            raise SystemExit(f"fid {fid} 未找到")

        entry = f"  - {{fileID: {TITLE}}}\n"

        # 1) 从旧父移除
        s, e = span(old_parent)
        body = src[s:e]
        if entry in body:
            src = src[:s] + body.replace(entry, "", 1) + src[e:]
            print(f"  已从 {gos.get(trs[old_parent]['go'], {}).get('name')} 移除标题")

        # 2) 加到框体（放在 list 之后，保证绘制在按钮之上）
        s, e = span(frame)
        body = src[s:e]
        if entry not in body:
            anchor = f"  - {{fileID: {LIST}}}\n"
            if anchor in body:
                body = body.replace(anchor, anchor + entry, 1)
            else:
                m = re.search(r"m_Children:\n", body)
                body = body[:m.end()] + entry + body[m.end():]
            src = src[:s] + body + src[e:]
            print("  已把标题加入框体的子列表（list 之后）")

        # 3) 改父指针
        s, e = span(TITLE)
        body = src[s:e]
        body = re.sub(r"m_Father: \{fileID: -?\d+\}", f"m_Father: {{fileID: {frame}}}", body, count=1)
        src = src[:s] + body + src[e:]
        open(CUR, "w", encoding="utf-8", newline="\n").write(src)

    # 4) 改为左上锚点，Pos 直观化（绝对位置不变）
    def setf(fid, pat, rep, label):
        src = open(CUR, encoding="utf-8").read()
        ms = list(DOC.finditer(src))
        for i, m in enumerate(ms):
            if m.group(2) == str(fid):
                s, e = m.start(), (ms[i + 1].start() if i + 1 < len(ms) else len(src))
                body = src[s:e]
                nb, n = re.subn(pat, lambda mm: rep, body, count=1)
                if n != 1:
                    raise SystemExit(f"[FAIL] {label}")
                open(CUR, "w", encoding="utf-8", newline="\n").write(src[:s] + nb + src[e:])
                return
        raise SystemExit(f"fid {fid}")

    setf(TITLE, r"m_AnchorMin: \{x: [-\d.]+, y: [-\d.]+\}", "m_AnchorMin: {x: 0, y: 1}", "title amin")
    setf(TITLE, r"m_AnchorMax: \{x: [-\d.]+, y: [-\d.]+\}", "m_AnchorMax: {x: 0, y: 1}", "title amax")
    setf(TITLE, r"m_Pivot: \{x: [-\d.]+, y: [-\d.]+\}", "m_Pivot: {x: 0, y: 1}", "title pivot")
    setf(TITLE, r"m_SizeDelta: \{x: [-\d.]+, y: [-\d.]+\}", "m_SizeDelta: {x: 198, y: 38.8}", "title size")
    setf(TITLE, r"m_AnchoredPosition: \{x: [-\d.]+, y: [-\d.]+\}", "m_AnchoredPosition: {x: 11.3, y: -11.3}", "title pos")
    print("  标题 -> 锚点左上 (0,1) / Pivot (0,1) / Pos (11.3, -11.3) / 198×38.8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
