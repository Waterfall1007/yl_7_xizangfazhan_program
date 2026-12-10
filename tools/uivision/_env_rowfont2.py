# -*- coding: utf-8 -*-
"""按 GameObject 找到 Text 组件，改 m_FontSize / m_FontStyle（粗体）。"""
import re, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A

PREF = r'Assets\UIPerfabs\环境panel.prefab'
FS = 20
BOLD = 1

docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
go_ids = set()
for tr in ['6000000000038302005', '6000000000323839005']:
    for c in t[tr]['children']:
        for c2 in t[c]['children']:
            if rows[c2]['name'] == 'Text':
                go_ids.add(t[c2]['go'])
print('text GOs:', sorted(go_ids))
if not go_ids:
    raise SystemExit('no text go found')

raw = io.open(PREF, encoding='utf-8', errors='replace').read() if False else open(PREF, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
n = 0
for i, blk in enumerate(parts):
    m = re.match(r'--- !u!114 &(\d+)', blk)
    if not m:
        continue
    if 'm_FontSize' not in blk:
        continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
    if not mg or mg.group(1) not in go_ids:
        continue
    nb = re.sub(r'm_FontSize: [0-9.]+', 'm_FontSize: %d' % FS, blk)
    nb = re.sub(r'm_FontStyle: -?\d+', 'm_FontStyle: %d' % BOLD, nb)
    if nb != blk:
        parts[i] = nb
        n += 1
print('patched text comps:', n)
if n:
    open(PREF, 'w', encoding='utf-8', newline='').write(''.join(parts))
    print('wrote', PREF)
