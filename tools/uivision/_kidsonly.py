# -*- coding: utf-8 -*-
"""Print direct children of a node (name, rect, active)."""
import io
import re
import sys

PREFAB = sys.argv[1]
NODE = sys.argv[2]


def main():
    raw = io.open(PREFAB, encoding='utf-8').read()
    blocks = re.split(r'(?m)^--- ', raw)
    go = {}   # fid -> dict(name, active, tr, comps)
    for b in blocks:
        m = re.match(r'!u!1 &(\d+)', b)
        if not m:
            continue
        fid = m.group(1)
        nm = re.search(r'(?m)^  m_Name: (.*)', b)
        act = re.search(r'(?m)^  m_IsActive: (\d)', b)
        tr = re.search(r'(?m)^  - component: \{fileID: (\d+)\}\n  m_GameObject: \{fileID: ' + fid + r'\}\n  m_Layer: \d+\n  m_Name: ' + re.escape((nm.group(1) if nm else '')), b)
        go[fid] = {'name': nm.group(1) if nm else '?', 'active': int(act.group(1)) if act else 1, 'tr': None}
        mm = re.search(r'component: \{fileID: (\d+)\}', b)
        trs = re.findall(r'- component: \{fileID: (\d+)\}', b)
        for t in trs:
            if re.search(r'(?m)^--- !u!224 &' + t, raw):
                go[fid]['tr'] = t
                break
    rect = {}
    for b in blocks:
        m = re.match(r'!u!224 &(\d+)', b)
        if not m:
            continue
        fid = m.group(1)
        mm = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
        if not mm:
            continue
        g = mm.group(1)
        a = re.search(r'm_AnchorMin: \{x: (-?[\d.]+), y: (-?[\d.]+)\}', b)
        sz = re.search(r'm_SizeDelta: \{x: (-?[\d.]+), y: (-?[\d.]+)\}', b)
        faid = re.search(r'm_Father: \{fileID: (\d+)\}', b)
        rect[g] = {'tr': fid, 'anchor': (float(a.group(1)), float(a.group(2))) if a else None,
                   'size': (float(sz.group(1)), float(sz.group(2))) if sz else None,
                   'father': faid.group(1) if faid else None}

    target = NODE
    if not target.isdigit():
        for g, d in go.items():
            if d['name'] == NODE:
                target = d['tr']
                break
    kids = [(g, d) for g, d in go.items() if g in rect and rect[g]['father'] == target]
    print('parent %s children: %d' % (target, len(kids)))
    for g, d in kids:
        r = rect[g]
        print('  %-34s tr=%-20s act=%d sizecalc=%s' % (d['name'], r['tr'], d['active'],
              'x%.1f y%.1f' % (r['size'] or (0, 0))))


main()
