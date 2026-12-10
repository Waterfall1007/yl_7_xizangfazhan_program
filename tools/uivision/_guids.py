# -*- coding: utf-8 -*-
"""按文件名在 guid_index.json 里反查 guid（打印所有匹配路径）。"""
import io, json, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
idx = json.load(io.open(os.path.join(ROOT, 'tools', 'uivision', 'out', 'guid_index.json'),
                        encoding='utf-8-sig'))
inv = {v.replace('\\', '/'): k for k, v in idx.items()}
print('索引条数', len(inv))
names = sys.argv[1:]
for n in names:
    hits = [(p, g) for p, g in inv.items() if p.endswith(n)]
    if not hits:
        print('-- 未找到 --', n)
    for p, g in hits:
        print('%-58s %s' % (g, p))
