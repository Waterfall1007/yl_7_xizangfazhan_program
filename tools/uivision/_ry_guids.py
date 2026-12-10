# -*- coding: utf-8 -*-
"""Resolve PNG paths -> sprite guid + textureType (from .meta)."""
import glob
import os
import re
import sys


def main():
    pats = sys.argv[1:]
    for pat in pats:
        for p in sorted(glob.glob(pat)):
            meta = p + '.meta'
            if not os.path.isfile(meta):
                print('%-58s NO META' % os.path.basename(p))
                continue
            txt = open(meta, encoding='utf-8', errors='replace').read()
            guid = re.search(r'^guid: (\w+)', txt, re.M)
            tt = re.search(r'textureType: (\d+)', txt)
            spr = 'spriteMode' in txt
            print('%-46s guid=%s textureType=%s spriteMode=%s'
                  % (os.path.basename(p), guid.group(1) if guid else '-',
                     tt.group(1) if tt else '-', spr))
    return 0


raise SystemExit(main())
