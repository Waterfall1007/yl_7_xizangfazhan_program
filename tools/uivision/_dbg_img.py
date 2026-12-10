# -*- coding: utf-8 -*-
"""Debug: what does image_info/text_info resolve to for the 检卡 card nodes."""
import io
import json
import os
import re
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
HERE = r'tools\uivision'
inv = {k: v for k, v in json.load(io.open(os.path.join(HERE, 'out', 'guid_index.json'),
                                          encoding='utf-8-sig')).items()}
docs, gos, trs, rows, root = A.layout(PREFAB, 3096, 1204)
raw = io.open(PREFAB, encoding='utf-8', errors='replace').read()


def comps(fid):
    go = trs[fid]['go']
    gi = re.search(r'^--- !u!1 &%s\n.*?(?=^--- !u!|\Z)' % go, raw, re.S | re.M)
    if not gi:
        return []
    m = re.search(r'm_Component:.*?((?:- component: \{fileID: \d+\}\n)+)', gi.group(0), re.S)
    if not m:
        return []
    out = []
    for cid in re.findall(r'fileID: (\d+)', m.group(1)):
        c = re.search(r'^--- !u!114 &%s\n.*?(?=^--- !u!|\Z)' % cid, raw, re.S | re.M)
        if c:
            out.append(c.group(0))
    return out


for fid in ('1432821833277005384', '3375962884724999206', '7587328291140964229',
            '2678233951449631719', '5362443242597876984'):
    print('==', fid, rows[fid]['name'])
    for body in comps(fid):
        sp = re.search(r'm_Sprite: \{fileID: (\d+)(?:, guid: (\w+))?', body)
        txt = re.search(r'm_Text: (.*)', body)
        if sp:
            guid = sp.group(2)
            print('   sprite fid=%s guid=%s -> %s (exists=%s)' % (
                sp.group(1), guid, inv.get(guid), os.path.isfile(inv.get(guid) or '')))
        if txt:
            print('   text=%r' % txt.group(1).strip())
        if not sp and not txt:
            print('   [other component]')
