# -*- coding: utf-8 -*-
"""Print children (transform id, GO id, active, name) of the 检卡 label/value holders."""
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


def kids(tr):
    m = re.search(r'm_Children:\n((?:  - \{fileID: \d+\}\n)*)', blk(r'^--- !u!224 &' + tr))
    return re.findall(r'fileID: (\d+)', m.group(1)) if m else []


def gname(tr):
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk(r'^--- !u!224 &' + tr)).group(1)
    nm = re.search(r'm_Name: (.*)', blk(r'^--- !u!1 &' + go)).group(1).strip().strip("'")
    try:
        nm = nm.encode().decode('unicode_escape')
    except Exception:
        pass
    return go, nm


for holder, label in (('3325978107235899537', 'labels'), ('5523128787025291125', 'values')):
    print('==', label)
    for i, k in enumerate(kids(holder)):
        go, nm = gname(k)
        act = re.search(r'm_IsActive: (\d)', blk(r'^--- !u!1 &' + go)).group(1)
        print('   [%d] tr=%s go=%s act=%s %s' % (i, k, go, act, nm))
