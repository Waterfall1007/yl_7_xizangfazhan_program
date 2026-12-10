# -*- coding: utf-8 -*-
"""Inspect sibling order + layout comps of 检卡 module holders."""
import io
import re
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

path = r'Assets\UIPerfabs\人员panel.prefab'
raw = io.open(path, encoding='utf-8', errors='replace').read()


def blk(pat):
    m = re.search(pat + r'.*?(?=^--- !u!|\Z)', raw, re.S | re.M)
    return m.group(0) if m else ''


def go_name(tr_fid):
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk(r'^--- !u!224 &' + tr_fid))
    if not go:
        return '?'
    gb = blk(r'^--- !u!1 &' + go.group(1))
    nm = re.search(r'm_Name: (.*)', gb)
    n = nm.group(1).strip() if nm else '?'
    if n.startswith("'"):
        n = n.strip("'").encode().decode('unicode_escape')
    return n


def kids(tr_fid):
    tb = blk(r'^--- !u!224 &' + tr_fid)
    m = re.search(r'm_Children:\n((?:  - \{fileID: \d+\}\n)*)', tb)
    if not m:
        return []
    return re.findall(r'fileID: (\d+)', m.group(1))


def comps(tr_fid):
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk(r'^--- !u!224 &' + tr_fid))
    gb = blk(r'^--- !u!1 &' + go.group(1))
    out = []
    for c in re.findall(r'- component: \{fileID: (\d+)\}', gb):
        cb = blk(r'^--- !u!114 &' + c)
        sc = re.search(r'm_Script: \{fileID: \d+, guid: (\w+), type: \d+\}', cb)
        typ = re.search(r'm_Script: \{fileID: (\d+)\}', cb)
        tag = sc.group(1)[:8] if sc else (typ.group(1) if typ else '?')
        sp = re.search(r'm_Spacing: ([\d.-]+)', cb)
        cw = re.search(r'm_ChildControlWidth: (\d)', cb)
        ce = re.search(r'm_ChildForceExpandWidth: (\d)', cb)
        ca = re.search(r'm_ChildAlignment: (-?\d+)', cb)
        if sp:
            tag += ' spacing=%s childW=%s expandW=%s align=%s' % (
                sp.group(1), cw.group(1) if cw else '?', ce.group(1) if ce else '?', ca.group(1) if ca else '?')
        out.append(tag)
    return out


docs, gos, trs, rows, root = A.layout(path, 3096, 1204)


def show(label, wanted):
    print('=====', label, wanted)
    for fid, r in rows.items():
        x, y, w, h = r['rect']
        if r['name'] == wanted[0] and abs(x - wanted[1]) < 4 and abs((1204 - (y + h)) - wanted[2]) < 8:
            print('  holder %s  rect=(%.1f,%.1f) %.0fx%.0f comps=%s' % (fid, x, y, w, h, comps(fid)))
            for i, k in enumerate(kids(fid)):
                rr = rows.get(k); rrr = (1204 - (rr['rect'][1] + rr['rect'][3])) if rr else 0
                print('    [%d] %-14s %5.0fx%5.0f  top=%.1f  comps=%s' % (i, go_name(k), rr['rect'][2], rr['rect'][3], rrr, comps(k)))
            return fid
    print('  NOT FOUND')
    return None


show('labels holder', ('GameObject', 649.7, 322.4))
show('values holder', ('data', 723.6, 322.4))
show('data root (mod1)', ('data', 829.5, 553.0))
show('header holder', ('GameObject', 678.1, 702.8))
show('item band', ('item', 487.8, 702.8))
show('content', ('Content', 483.4, 734.7))


