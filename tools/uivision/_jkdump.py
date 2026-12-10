# -*- coding: utf-8 -*-
"""Dump raw YAML for the nodes that need hand fixing (stretched Content, title/bar z-order)."""
import io
import re
import sys

path = r'Assets\UIPerfabs\人员panel.prefab'
raw = io.open(path, encoding='utf-8', errors='replace').read()

targets = [
    ('Content(9200642057342441174)', r'^--- !u!224 &9200642057342441174'),
    ('mod1 wrapper(22746660081423139)', r'^--- !u!224 &22746660081423139'),
    ('mod2 wrapper(4031311408908974039)', r'^--- !u!224 &4031311408908974039'),
]

for label, pat in targets:
    m = re.search(pat + r'.*?(?=^--- !u!|\Z)', raw, re.S | re.M)
    print('===== %s' % label)
    print(m.group(0) if m else 'MISSING')
