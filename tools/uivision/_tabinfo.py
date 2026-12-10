# -*- coding: utf-8 -*-
import re, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
raw = open(PREF, encoding='utf-8', errors='replace').read()
def go_of(tr): return t[tr]['go']
def info(tr):
    go = go_of(tr)
    i = raw.find('--- !u!1 &' + go)
    seg = raw[i:i+1400]
    mg = re.search(r'm_Component:\n((?:  - component: \{fileID: \d+\}\n)+)', seg)
    ids = re.findall(r'fileID: (\d+)', mg.group(1)) if mg else []
    cls = []
    for cid in ids:
        mm = re.search(r'--- !u!(\d+) &' + cid, raw)
        cls.append(mm.group(1) if mm else '?')
    print(rows[tr]['name'], tr, 'go', go, 'comps', cls)
    for cid in ids:
        mm = re.search(r'--- !u!114 &' + cid + r'\n[\s\S]{0,600}', raw)
        if mm:
            sm = re.search(r'm_Script: \{fileID: 11500000, guid: (\w+)', mm.group(0))
            fs = re.search(r'm_FontSize: [0-9.]+', mm.group(0))
            col = re.search(r'm_Color: \{r: [^}]+\}', mm.group(0))
            txt = re.search(r'm_Text: (.*)', mm.group(0))
            print('   comp', cid, 'script=' + (sm.group(1)[:8] if sm else '-'), fs.group(0) if fs else '', col.group(0) if col else '', (txt.group(1)[:30] if txt else ''))
for tr in ['1257031062135985645','6630034513373001681','5847482094272204642','5094567074237745639']:
    try: info(tr)
    except Exception as e: print(tr, 'ERR', e)
