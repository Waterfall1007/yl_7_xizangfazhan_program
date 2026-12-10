# -*- coding: utf-8 -*-
"""List every custom script in the prefab with its GameObject name."""
import io
import os
import re
from collections import defaultdict

P = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])

GUID2CS = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.cs.meta'):
            p = os.path.join(root, f[:-5])
            try:
                g = re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)
                GUID2CS[g] = os.path.basename(p)
            except Exception:
                pass


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def dec(s):
    if not s:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode().decode('unicode_escape') if '\\u' in s else s


go_name, go_comp = {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_comp[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]

rows = []
for sid, (cls, b) in segs.items():
    if cls != 114:
        continue
    sp = field(b, 'm_Script') or ''
    gm = re.search(r'guid: (\w+)', sp)
    cs = GUID2CS.get(gm.group(1)) if gm else None
    if not cs:
        continue
    go = 0
    m = re.search(r'\n  m_GameObject: \{fileID: (-?\d+)\}', b)
    if m:
        go = int(m.group(1))
    rows.append((go_name.get(go, '?'), cs))

by = defaultdict(list)
for nm, cs in rows:
    by[nm].append(cs)
for nm in sorted(by):
    print('%-24s %s' % (nm[:24], ', '.join(sorted(set(by[nm])))))
