# -*- coding: utf-8 -*-
"""人员定位 井巷列表：深拷贝行模板，生成静态根行 + 21 个子行（无运行时数据源时用）。

用法：
  python _ry_rows.py                      # 生成 22 行
  python _ry_rows.py --remove             # 删掉生成的静态行（回到只有模板的状态）
  python _ry_rows.py --dry-run
"""
import argparse
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apply_rect import find, layout  # noqa: E402

PREFAB = os.path.join('Assets', 'UIPerfabs', '人员panel.prefab')
TPL = 'Left/bg/井巷List (2)/DeviceList/RYItem'
CONTENT = 'Left/bg/井巷List (2)/DeviceList/Image/ScrollRect/Viewport/Content'

ROOT_NAME = '井巷工程'
ROWS = ['3890平巷', '3900平巷', '3910平巷', '3920平巷', '3930平巷', '3940平巷',
        '3950平巷', '3960平巷', '3970平巷', '3980平巷', '3990平巷',
        '3950分段平巷', '3960分段平巷', '3970分段平巷', '3980分段平巷', '3990分段平巷',
        '3850分段平巷', '3860分段平巷', '3870分段平巷', '3880分段平巷', '3890分段平巷']

BLOCK = re.compile(r'--- !u!(\d+) &(\d+)\n')
ID_MIN, ID_MAX = 10 ** 17, 2 ** 63 - 2
PREFIX = 'RYItem_row'          # 生成行的名字前缀，便于 --remove


def blocks_of(raw):
    marks = [(m.start(), m.group(1), m.group(2)) for m in BLOCK.finditer(raw)]
    out = []
    for i, (pos, cls, fid) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(raw)
        out.append((cls, fid, raw[pos:end]))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--prefab', default=PREFAB)
    ap.add_argument('--remove', action='store_true')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    docs, gos, trs, rows, root = layout(a.prefab, 3096, 1204)
    hits = find(rows, CONTENT)
    if len(hits) != 1:
        print(f'!! content {CONTENT!r}: {len(hits)} matches')
        return 1
    content = hits[0]
    raw = open(a.prefab, encoding='utf-8', errors='replace').read()
    blocks = blocks_of(raw)
    byid = {fid: (cls, text) for cls, fid, text in blocks}

    if a.remove:
        keep = [b for b in blocks if not (b[0] == '1' and False)]
        # 1) 从 Content 的 m_Children 里摘掉生成行
        ccls, ctext = byid[content]
        drop = set()
        for fid, row in rows.items():
            if row.get('parent') == content and str(row.get('name', '')).startswith(PREFIX):
                drop.add(str(fid))
        if not drop:
            print('没有找到生成的行（可能已经删过）')
            return 0
        def strip_children(text):
            return re.sub(r'  - \{fileID: -?\d+\}\n',
                          lambda m: '' if m.group(0).split(':')[1].strip(' {}') in drop else m.group(0),
                          text)
        out = []
        for cls, fid, text in blocks:
            if fid in drop:
                continue
            if fid in {str(row['go']) for fid, row in rows.items() if str(fid) in drop}:
                continue
            out.append((cls, fid, strip_children(text) if fid == content else text))
        new = ''.join(t for _, _, t in out)
        open(a.prefab, 'w', encoding='utf-8', newline='').write(new)
        print(f'removed {len(drop)} rows')
        return 0

    # 模板子树（含全部后代 transform）
    tpl_hits = find(rows, TPL)
    if len(tpl_hits) != 1:
        print(f'!! template: {len(tpl_hits)} matches')
        return 1
    tpl = tpl_hits[0]

    def subtree(tf):
        out = [tf]
        kids = re.findall(r'  - \{fileID: (-?\d+)\}\n',
                          byid[tf][1].split('m_Children:')[1].split('m_Father')[0]) if 'm_Children:' in byid[tf][1] else []
        for k in kids:
            out += subtree(k)
        return out

    sub = subtree(tpl)
    # 每个 transform 的 GO 与其全部组件
    all_ids = []
    for tf in sub:
        tcls, ttext = byid[tf]
        go = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', ttext).group(1)
        comps = re.findall(r'component: \{fileID: (-?\d+)\}', byid[go][1])
        all_ids.append(tf)
        if go not in all_ids:
            all_ids.append(go)
        for c in comps:
            if c not in all_ids:
                all_ids.append(c)

    used = set(byid)
    total = 1 + len(ROWS)
    added = []
    # Content 现有子节点（按序），新行插到模板之后
    ctext = byid[content][1]
    cm = re.search(r'^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)+)', ctext, re.M)
    if cm:
        base_children = re.findall(r'  - \{fileID: (-?\d+)\}\n', cm.group(1))
        span = (cm.start(), cm.end())
    else:
        cm = re.search(r'^  m_Children: \[\]\n', ctext, re.M)
        if not cm:
            print('!! Content m_Children not recognised')
            return 1
        base_children = []
        span = (cm.start(), cm.end())
    insert_at = base_children.index(str(tpl)) + 1 if str(tpl) in base_children else len(base_children)
    new_children = list(base_children)

    for n in range(total):
        idmap = {}
        for i in all_ids:
            while True:
                cand = str(random.randint(ID_MIN, ID_MAX))
                if cand not in used:
                    used.add(cand)
                    idmap[str(i)] = cand
                    break
        name = f'{PREFIX}{n}'
        for i in all_ids:
            cls, text = byid[i]
            body = text
            body = re.sub(r'^--- !u!(\d+) &-?\d+', rf'--- !u!\1 &{idmap[str(i)]}', body, count=1, flags=re.M)
            for old, new in idmap.items():
                body = body.replace(f'fileID: {old}', f'fileID: {new}')
            if i == tpl:                                   # 子树根
                body = re.sub(r'^  m_Father: \{fileID: -?\d+\}',
                              f'  m_Father: {{fileID: {content}}}', body, count=1, flags=re.M)
                body = re.sub(r'^  m_RootOrder: \d+', '  m_RootOrder: 0', body, count=1, flags=re.M)
                body = re.sub(r'^  m_Name: .*$', f'  m_Name: {name}', body, count=1, flags=re.M)
                body = re.sub(r'^  m_IsActive: \d', '  m_IsActive: 1', body, count=1, flags=re.M)
            elif cls == '1':
                body = re.sub(r'^  m_IsActive: \d', '  m_IsActive: 1', body, count=1, flags=re.M)
            added.append((cls, idmap[str(i)], body, name, n))
        new_children.insert(insert_at + n, idmap[str(tpl)])

    # Content m_Children 重写
    ctext_new = ctext[:span[0]] + '  m_Children:\n' + ''.join(f'  - {{fileID: {c}}}\n' for c in new_children) + ctext[span[1]:]
    raw = raw.replace(ctext, ctext_new, 1)
    for cls, fid, body, _, _ in added:
        if not body.endswith('\n'):
            body += '\n'
        raw += body

    if a.dry_run:
        print(f'(dry run) would add {total} rows ({len(added)} docs)')
        return 0
    open(a.prefab, 'w', encoding='utf-8', newline='').write(raw)
    print(f'wrote {a.prefab}: +{total} rows, +{len(added)} docs')
    return 0


if __name__ == '__main__':
    sys.exit(main())
