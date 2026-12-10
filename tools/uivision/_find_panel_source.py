# -*- coding: utf-8 -*-
"""How is the env panel created at runtime? Scan C# (GBK) for the panel name and
for prefab-loading APIs."""
import os, re, io

ROOT = r'C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program'
PATTERNS = ['环境panel', 'huanjing', 'HuanJing', 'Resources.Load', 'AssetBundle',
            'LoadAsset', '环境面板']


def read(p):
    b = open(p, 'rb').read()
    for enc in ('utf-8', 'gbk'):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode('utf-8', errors='replace')


hits = {}
for dirpath, dirs, files in os.walk(os.path.join(ROOT, 'Assets')):
    for f in files:
        if not f.endswith('.cs'):
            continue
        p = os.path.join(dirpath, f)
        s = read(p)
        for pat in PATTERNS:
            if pat in s:
                for i, line in enumerate(s.splitlines(), 1):
                    if pat in line:
                        hits.setdefault(pat, []).append(
                            (os.path.relpath(p, ROOT), i, line.strip()[:110]))

for pat in PATTERNS:
    lst = hits.get(pat, [])
    print('===== %s : %d hits' % (pat, len(lst)))
    for r, i, l in lst[:14]:
        print('   %s:%d  %s' % (r, i, l))
