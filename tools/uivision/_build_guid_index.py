# -*- coding: utf-8 -*-
"""Rebuild tools/uivision/out/guid_index.json  ({guid: asset path}) from .meta files.

The mock renderer resolves an Image's m_Sprite guid to a texture through this index,
so every newly imported slice must appear here or it renders as nothing.
"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'tools', 'uivision', 'out', 'guid_index.json')


def main():
    idx = {}
    for base, _dirs, files in os.walk(os.path.join(ROOT, 'Assets')):
        for f in files:
            if not f.endswith('.meta'):
                continue
            asset = f[:-5]
            if not asset.lower().endswith(('.png', '.jpg', '.jpeg', '.tga', '.psd')):
                continue
            p = os.path.join(base, f)
            txt = open(p, encoding='utf-8', errors='replace').read()
            m = re.search(r'^guid: (\w+)', txt, re.M)
            if not m:
                continue
            rel = os.path.join(base, asset)
            idx[m.group(1)] = os.path.relpath(rel, ROOT)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(idx, fh, ensure_ascii=False, indent=1)
    print('wrote %s (%d sprites)' % (OUT, len(idx)))
    for g in ('66a87e483f12cb24c99fb78321e34519', 'ec1eb3c96d641bf4eb9ad02d7bac8f3a',
              '9b2645d479849b241af22a4eba73587f', '974682dd31a406e4793cd818ecc3638d'):
        print('  %s -> %s' % (g[:8], idx.get(g, 'MISSING')))
    return 0


raise SystemExit(main())
