# -*- coding: utf-8 -*-
"""Clone a DOTweenAnimation component onto another GameObject.

The 检卡 ring animates with a DOTweenAnimation that spins its target -360° over
10 s in an infinite loop; swapping the ring art kept the component on the old
layers only, so this adds the same tween to the node that now shows the design
ring.

Usage:
  python add_rotate.py PREFAB --target TR [--template COMP] [--duration 10]
                              [--end-z -360] [--shape ROTATE]

TR is the RectTransform fileID of the node that should spin; the component is
attached to that node's GameObject and its tween target set to TR.
"""
import argparse
import io
import re
import sys


def blocks(raw):
    return re.split(r'(?m)^--- ', raw)


def find_block(raw, cls, fid):
    for b in blocks(raw):
        if b.startswith('!u!%s &%s' % (cls, fid)):
            return b
    return None


def max_file_id(raw):
    ids = [int(v) for v in re.findall(r'(?m)^--- !u!\d+ &(\d+)$', raw)]
    return max(ids)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('--target', required=True)
    ap.add_argument('--template', default=None)
    ap.add_argument('--duration', default='10')
    ap.add_argument('--end-z', default='-360')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    raw = io.open(a.prefab, encoding='utf-8').read()

    tr = find_block(raw, '224', a.target)
    if tr is None:
        print('!! no transform', a.target)
        return 1
    go = re.search(r'm_GameObject: \{fileID: (\d+)\}', tr).group(1)

    if a.template:
        tmpl = find_block(raw, '114', a.template)
        if tmpl is None:
            print('!! no component', a.template)
            return 1
    else:  # first DOTweenAnimation component in the file
        tmpl = None
        for b in blocks(raw):
            if b.startswith('!u!114') and 'guid: 4d0390bd8b8ffd640b34fe25065ff1df' in b:
                tmpl = b
                break
        if tmpl is None:
            print('!! no DOTweenAnimation template found')
            return 1

    new_id = str(max_file_id(raw) + 137)
    body = re.sub(r'^!u!114 &\d+', '!u!114 &' + new_id, tmpl)
    body = re.sub(r'm_GameObject: \{fileID: \d+\}',
                  'm_GameObject: {fileID: %s}' % go, body)
    body = re.sub(r'\n  target: \{fileID: \d+\}',
                  '\n  target: {fileID: %s}' % a.target, body)
    body = re.sub(r'\n  duration: [\d.]+', '\n  duration: %s' % a.duration, body)
    body = re.sub(r'endValueV3: \{x: -?[\d.]+, y: -?[\d.]+, z: -?[\d.]+\}',
                  'endValueV3: {x: 0, y: 0, z: %s}' % a.end_z, body)
    body = body.rstrip('\n') + '\n'

    go_block = find_block(raw, '1', go)
    if go_block is None:
        print('!! no GameObject', go)
        return 1
    if ('- component: {fileID: %s}' % new_id) in raw:
        print('already present')
        return 0
    last = list(re.finditer(r'(?m)^  - component: \{fileID: \d+\}$', go_block))[-1]
    new_go = go_block[:last.end()] + '\n  - component: {fileID: %s}' % new_id + go_block[last.end():]

    out = raw.replace(go_block, new_go)
    if not out.endswith('\n'):
        out += '\n'
    out += '--- %s' % body

    print('attach DOTweenAnimation %s to <%s> (go %s), target %s, %.0f°/s -> %ss'
          % (new_id, re.search(r'm_Name: (.*)', go_block).group(1), go,
             a.target, 360.0 / float(a.duration), a.duration))
    if a.dry_run:
        print('(dry run)')
        return 0
    io.open(a.prefab, 'w', encoding='utf-8', newline='\n').write(out)
    print('wrote', a.prefab)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
