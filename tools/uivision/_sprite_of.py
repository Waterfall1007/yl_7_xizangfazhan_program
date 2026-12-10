# -*- coding: utf-8 -*-
"""打印某个节点 Image 的 m_Sprite（guid 解析成路径）与 m_Color/m_Enabled/m_LocalScale。"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from apply_rect import layout, find  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
IDX = os.path.join(HERE, 'out', 'guid_index.json')
inv = {}
if os.path.isfile(IDX):
    inv = {k: v for k, v in json.load(io.open(IDX, encoding='utf-8-sig')).items()}


def block_of(raw, did):
    start = raw.index('--- !u!%s &%s' % (did[0], did[1])) if isinstance(did, tuple) else None
    return start


def main():
    prefab = sys.argv[1]
    specs = sys.argv[2:]
    docs, gos, trs, rows, root = layout(prefab, 3096, 1204)
    raw = io.open(prefab, encoding='utf-8', errors='replace').read()
    blocks = {}
    for m in re.finditer(r'^--- !u!(\d+) &(\d+)', raw, re.M):
        blocks[int(m.group(2))] = (m.group(1), m.start())
    for spec in specs:
        hits = find(rows, spec)
        if len(hits) != 1:
            print('!! %r: %d matches' % (spec, len(hits)))
            continue
        fid = hits[0]
        go = trs[fid]['go']
        print('== %s  (GO %s, active=%s)' % (spec, go, gos.get(go, {}).get('active')))
        # transform scale
        tr = docs.get(fid)
        if tr:
            m = re.search(r'm_LocalScale: \{x: ([\d.eE+-]+), y: ([\d.eE+-]+)', tr[1])
            if m:
                print('   scale', m.group(1), m.group(2))
        for did, (cls, body) in docs.items():
            if cls != '114':
                continue
            if not re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
                continue
            sp = re.search(r'm_Sprite: \{fileID: (\d+)(?:, guid: (\w+))?', body)
            g = sp.group(2) if sp and sp.group(2) else None
            path = inv.get(g, '?') if g else '(无贴图 fileID=%s)' % (sp.group(1) if sp else '?')
            col = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', body)
            en = re.search(r'm_Enabled: (\d)', body)
            scr = re.search(r'm_Script: \{fileID: \d+, guid: (\w+)', body)
            print('   [114] sprite=%s color=%s enabled=%s script=%s'
                  % (path, col.groups() if col else '-', en.group(1) if en else '-',
                     (scr.group(1)[:8] if scr else '-')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
