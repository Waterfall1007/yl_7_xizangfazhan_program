# -*- coding: utf-8 -*-
"""给 _ry_rows.py 生成的静态行填文字、命名、调根行、隐藏叶子箭头、设行距。

  python _ry_rows_fix.py [--prefab ...]
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_rect import find, layout  # noqa: E402

PREFAB = os.path.join('Assets', 'UIPerfabs', '人员panel.prefab')
CONTENT = 'Left/bg/井巷List (2)/DeviceList/Image/ScrollRect/Viewport/Content'

ROOT_NAME = '井巷工程'
ROWS = ['3890平巷', '3900平巷', '3910平巷', '3920平巷', '3930平巷', '3940平巷',
        '3950平巷', '3960平巷', '3970平巷', '3980平巷', '3990平巷',
        '3950分段平巷', '3960分段平巷', '3970分段平巷', '3980分段平巷', '3990分段平巷',
        '3850分段平巷', '3860分段平巷', '3870分段平巷', '3880分段平巷', '3890分段平巷']

BLOCK = re.compile(r'--- !u!(\d+) &(\d+)\n')


def esc(s):
    return ''.join(c if ord(c) < 128 else '\\u%04X' % ord(c) for c in s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--prefab', default=PREFAB)
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    raw = open(a.prefab, encoding='utf-8', errors='replace').read()
    content = find(rows, CONTENT)[0]

    marks = [(m.start(), m.group(1), m.group(2)) for m in BLOCK.finditer(raw)]
    spans = {}
    for i, (pos, cls, fid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(raw)
        spans[fid] = [cls, pos, end, raw[pos:end]]

    kids = rows[content]['children']
    print(f'Content 子节点 {len(kids)} 个')

    def child_of(parent, name):
        hit = [fid for fid, r in rows.items() if r.get('parent') == parent and r.get('name') == name]
        return hit[0] if len(hit) == 1 else None

    # 行距 0.05（设计稿 32.05 = 32 + 0.05）
    cgo = trs[content]['go']
    for cid in re.findall(r'component: \{fileID: (-?\d+)\}', spans[cgo][3]):
        if 'm_Spacing:' in spans[cid][3]:
            spans[cid][3] = re.sub(r'(m_Spacing: )[-0-9.]+', r'\g<1>0.05', spans[cid][3], count=1)

    names = [ROOT_NAME] + ROWS
    changed = 0
    for n, name in enumerate(names):
        rowfid = kids[n]
        cp = child_of(rowfid, 'ContentPanel')
        tx = child_of(cp, 'Text')
        tg = child_of(cp, 'Toggle')
        ab = child_of(cp, 'ArrowButton')
        if not cp or not tx:
            print(f'!! row {n}: cp={cp} tx={tx}')
            return 1

        # 行改名，便于以后查找
        rgo = trs[rowfid]['go']
        spans[rgo][3] = re.sub(r'^  m_Name: .*$', f'  m_Name: RYItem_row{n}', spans[rgo][3], count=1, flags=re.M)

        # 文字
        tgo = trs[tx]['go']
        for cid in re.findall(r'component: \{fileID: (-?\d+)\}', spans[tgo][3]):
            if 'm_Text:' in spans[cid][3]:
                spans[cid][3] = re.sub(r'^  m_Text: .*$',
                                       lambda _m, _s=esc(name): '  m_Text: "' + _s + '"',
                                       spans[cid][3], count=1, flags=re.M)
                changed += 1

        # 目标位置（设计稿绝对坐标）：根行 复选框 61.5 / 文字 118.5 / 三角 93；子行 复选框 117 / 文字 160
        # ContentPanel 中心 x = 257（面板左 52 + 半宽 205），y 用相对行顶的偏移换算
        def set_ap(fid, x, y):
            spans[fid][3] = re.sub(r'  m_AnchoredPosition: \{x: [-0-9.]+, y: [-0-9.]+\}',
                                   '  m_AnchoredPosition: {x: %.4f, y: %.4f}' % (x, y),
                                   spans[fid][3], count=1)

        if n > 0:                       # 叶子行：隐藏箭头，复选框/文字按设计左沿
            if ab:
                ago = trs[ab]['go']
                spans[ago][3] = re.sub(r'^  m_IsActive: \d', '  m_IsActive: 0',
                                       spans[ago][3], count=1, flags=re.M)
            set_ap(tg, 117.0 + 9.55 - 257.0, 0.5)
            set_ap(tx, 160.0 + 150.0 - 257.0, 0.0)
        else:                           # 根行：复选框 61.5、文字 118.5、三角 93，并上移到设计基线
            set_ap(tg, 61.5 + 9.55 - 257.0, 5.45)
            set_ap(tx, 118.5 + 150.0 - 257.0, 4.3)
            if ab:
                ch = child_of(ab, 'chevron')
                if ch:
                    # chevron 的父节点是 ArrowButton（左沿 96.7、宽 55.3，中心 124.35）
                    set_ap(ch, 93.0 + 10.0 - 124.35, -0.2)

    preamble = raw[:marks[0][0]]
    out = preamble + ''.join(t for _, _, _, t in sorted(spans.values(), key=lambda v: v[1]))
    open(a.prefab, 'w', encoding='utf-8', newline='').write(out)
    print(f'wrote {a.prefab}: {changed} texts, {len(names)} rows')
    return 0


if __name__ == '__main__':
    sys.exit(main())
