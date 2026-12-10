# -*- coding: utf-8 -*-
"""Summarise every DOTweenAnimation in a prefab: host, target, type, duration, rotation.

Usage: python _jktweens.py [prefab]
"""
import io
import re
import sys

PREFAB = sys.argv[1] if len(sys.argv) > 1 else r'Assets\UIPerfabs\人员panel.prefab'
DOTWEEN_GUID = '4d0390bd8b8ffd640b34fe25065ff1df'
TYPES = {0: 'Move', 1: 'MoveX', 2: 'MoveY', 3: 'MoveZ', 4: 'Rotate', 5: 'Scale',
         6: 'Color', 7: 'Fade', 8: 'Text', 9: 'Punch', 10: 'Shake', 11: 'Camera',
         12: 'Rect', 13: 'RotateX', 14: 'RotateY', 21: 'Rotate'}


def main() -> int:
    raw = io.open(PREFAB, encoding='utf-8').read()
    blocks = re.split(r'(?m)^--- ', raw)
    names, tr2go = {}, {}
    for b in blocks:
        m = re.match(r'!u!1 &(\d+)', b)
        if m:
            mm = re.search(r'm_Name: (.*)', b)
            names[m.group(1)] = mm.group(1) if mm else '?'
        m = re.match(r'!u!224 &(\d+)', b)
        if m:
            mm = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            if mm:
                tr2go[m.group(1)] = mm.group(1)
                tr2go[m.group(1)] = mm.group(1)

    for b in blocks:
        if not (b.startswith('!u!114') and DOTWEEN_GUID in b):
            continue
        cid = re.match(r'!u!114 &(\d+)', b).group(1)
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)
        tgt = re.search(r'(?m)^  target: \{fileID: (\d+)\}', b)
        dur = re.search(r'(?m)^  duration: ([\d.]+)', b)
        z = re.search(r'endValueV3: \{x: (-?[\d.]+), y: (-?[\d.]+), z: (-?[\d.]+)\}', b)
        at = re.search(r'(?m)^  animationType: (\d+)', b)
        loops = re.search(r'(?m)^  loops: (-?\d+)', b)
        tgt_fid = tgt.group(1) if tgt else ''
        # target is a transform id -> find the GameObject name through the transform block
        tgt_name = '?'
        for bb in blocks:
            if bb.startswith('!u!224 &' + tgt_fid):
                mm = re.search(r'm_GameObject: \{fileID: (\d+)\}', bb)
                if mm:
                    tgt_name = names.get(mm.group(1), '?')
                break
        typ = int(at.group(1)) if at else -1
        print('%-20s host=%-12s target=%-14s type=%-6s dur=%-5s z=%-6s loops=%s' % (
            cid, names.get(go, '?'), tgt_name, TYPES.get(typ, typ),
            dur.group(1) if dur else '-', z.group(3) if z else '-',
            loops.group(1) if loops else '-'))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
