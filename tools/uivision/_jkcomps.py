# -*- coding: utf-8 -*-
"""List components (fileID, class, script name/guid, animation refs) for a subtree.

Usage: python _jkcomps.py TR [TR ...] [--depth N]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import apply_rect as A  # noqa: E402

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
CANVAS = (3096, 1204)
SCRIPT_NAMES = {}
GUID_DIR = r'Assets'


def script_index():
    """guid -> script class name, by scanning every .cs.meta in Assets."""
    idx = {}
    for root, _dirs, files in os.walk(GUID_DIR):
        for f in files:
            if not f.endswith('.cs.meta'):
                continue
            p = os.path.join(root, f)
            try:
                head = open(p, encoding='utf-8', errors='replace').read(400)
            except OSError:
                continue
            m = re.search(r'guid: ([0-9a-f]{32})', head)
            if m:
                idx[m.group(1)] = f[:-len('.cs.meta')]
    return idx


def main() -> int:
    argv = [a for a in sys.argv[1:] if not a.startswith('--')]
    depth = 99
    for a in sys.argv[1:]:
        if a.startswith('--depth='):
            depth = int(a.split('=')[1])
    global SCRIPT_NAMES
    SCRIPT_NAMES = script_index()
    docs, gos, trs, rows, root = A.layout(PREFAB, *CANVAS)

    def comps_of(go):
        out = []
        for fid, (cls, body) in docs.items():
            if 'm_GameObject: {fileID: %s}' % go in body and cls in ('MonoBehaviour', 'Animation', 'Animator', 'PlayableDirector'):
                guid = re.search(r'guid: ([0-9a-f]{32})', body)
                name = SCRIPT_NAMES.get(guid.group(1), '?') if guid else cls
                extra = ''
                if cls == 'Animation':
                    clips = re.findall(r'm_Animation:\s*\{fileID: (\d+)', body)
                    extra = ' clips=%s' % (','.join(clips) or '-')
                if cls == 'MonoBehaviour' and 'm_Script' in body and guid is None:
                    extra = ' builtin'
                out.append('%s#%s %s%s' % (cls, fid, name, extra))
        return out

    def walk(fid, d, prefix=''):
        r = rows.get(fid)
        if r is None:
            return
        cs = comps_of(trs[fid]['go'])
        print('%-*s%s  rect(%.0f,%.0f,%.0f,%.0f) act=%s' % (
            d * 2, '', r['name'], r['rect'][0], CANVAS[1] - (r['rect'][1] + r['rect'][3]),
            r['rect'][2], r['rect'][3],
            gos.get(trs[fid]['go'], {}).get('active', '?')))
        for c in cs:
            print('%-*s  - %s' % (d * 2, '', c))
        if d >= depth:
            return
        for c in trs[fid]['children']:
            walk(c, d + 1)

    for spec in argv:
        hits = A.find(rows, spec)
        for h in hits:
            print('== %s' % spec)
            walk(h, 0)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
