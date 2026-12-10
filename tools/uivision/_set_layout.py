# -*- coding: utf-8 -*-
"""Set numeric fields (m_Spacing / padding) on a layout group component.

python _set_layout.py PREFAB --node NODE --spacing 11 [--pad-top N] [--pad-left N]
--node accepts a design path, a unique name, or a RectTransform fileID.
"""
import argparse
import re
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('--node', required=True)
    ap.add_argument('--spacing', default=None)
    ap.add_argument('--pad-top', default=None)
    ap.add_argument('--pad-left', default=None)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    raw = open(a.prefab, encoding='utf-8', errors='replace').read()
    docs, gos, trs, rows, root = A.layout(a.prefab, 3096, 1204)
    hits = A.find(rows, a.node)
    if len(hits) != 1:
        print(f'!! --node {a.node!r}: {len(hits)} matches')
        return 1
    tr = hits[0]
    go = rows[tr]['go'] if 'go' in rows[tr] else None
    if go is None:
        m = re.search(r'm_GameObject: \{fileID: (\d+)\}', raw[raw.index('&' + tr):])
        go = m.group(1)

    # find the GO block, then each component with m_Spacing
    go_block = re.search(r'^--- !u!1 &' + go + r'\n.*?(?=^--- !u!|\Z)', raw, re.S | re.M)
    changed = 0
    for cid in re.findall(r'- component: \{fileID: (\d+)\}', go_block.group(0)):
        m = re.search(r'^--- !u!114 &' + cid + r'\n.*?(?=^--- !u!|\Z)', raw, re.S | re.M)
        if not m or 'm_Spacing:' not in m.group(0):
            continue
        body = m.group(0)
        if a.spacing is not None:
            body = re.sub(r'm_Spacing: [\d.-]+', 'm_Spacing: ' + a.spacing, body)
        if a.pad_top is not None:
            body = re.sub(r'(m_Padding:\n  m_Left: [\d.-]+\n  m_Right: [\d.-]+\n  m_Top: )[\d.-]+',
                          r'\g<1>' + a.pad_top, body)
        if a.pad_left is not None:
            body = re.sub(r'(m_Padding:\n  m_Left: )[\d.-]+', r'\g<1>' + a.pad_left, body)
        print('~ comp %s spacing/padding updated' % cid)
        raw = raw.replace(m.group(0), body)
        changed += 1
    if not changed:
        print('!! no layout group found')
        return 1
    if a.dry_run:
        print('(dry-run, not written)')
        return 0
    open(a.prefab, 'w', encoding='utf-8', newline='').write(raw)
    print('wrote', a.prefab)
    return 0


sys.exit(main())
