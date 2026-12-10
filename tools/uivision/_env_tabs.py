# -*- coding: utf-8 -*-
import re, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A

PREF = r'Assets\UIPerfabs\环境panel.prefab'
docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
raw = open(PREF, encoding='utf-8', errors='replace').read()
am = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'--- !u!1 &(\d+)\nGameObject:[\s\S]{0,700}?m_IsActive: (\d)', raw))
def top(r): return 1204 - r[1] - r[3]
def rec(tr, d=0, maxd=2):
    if tr not in rows: 
        print('  '*d + '?? %s (no rect row)' % tr); return
    r = rows[tr]
    print('  '*d + '%-16s [%s] x=%.1f top=%.1f %.1fx%.1f act=%s spr=%s txt=%r' % (
        r['name'], tr, r['rect'][0], top(r['rect']), r['rect'][2], r['rect'][3],
        am.get(t[tr]['go'], '?'), (r.get('sprite') or '-')[:8], r.get('text')))
    if d < maxd:
        for c in t[tr]['children']:
            rec(c, d+1, maxd)
for tr in ['4558556250530731692', '1004356826531810907', '7228299191644053991']:
    rec(tr, 0, 2)
