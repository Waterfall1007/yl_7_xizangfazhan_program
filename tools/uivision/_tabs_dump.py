# -*- coding: utf-8 -*-
import re, sys
sys.path.insert(0, r'tools\uivision')
import apply_rect as A

def act_map(path):
    raw = open(path, encoding='utf-8', errors='replace').read()
    return dict((m.group(1), int(m.group(2))) for m in re.finditer(r'--- !u!1 &(\d+)\nGameObject:[\s\S]{0,700}?m_IsActive: (\d)', raw))

def dump(prefab, names, maxd=2):
    docs, g, t, rows, root = A.layout(prefab, 3096, 1204)
    am = act_map(prefab)
    print('='*18, prefab.split('\\')[-1])
    def top(r): return 1204 - r[1] - r[3]
    def rec(tr, d=0):
        r = rows[tr]
        print('  '*d + '%-16s [%s] x=%.1f top=%.1f %.1fx%.1f act=%s spr=%s txt=%r' % (
            r['name'], tr, r['rect'][0], top(r['rect']), r['rect'][2], r['rect'][3],
            am.get(t[tr]['go'], '?'), (r.get('sprite') or '-')[:8], r.get('text')))
        if d < maxd:
            for c in t[tr]['children']:
                rec(c, d+1)
    def walk(tr):
        if rows[tr]['name'] in names:
            rec(tr, 0); return
        for c in t[tr]['children']:
            walk(c)
    walk(root)

dump(r'Assets\UIPerfabs\视频panel.prefab', {'tab条', 'tab条_井巷', 'tab条_设备', 'Changebuttons'}, 2)
dump(r'Assets\UIPerfabs\环境panel.prefab', {'tab条_井巷', 'tab条_设备', 'Changebuttons', 'Changebuttons (1)'}, 2)
