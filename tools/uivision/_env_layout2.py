# -*- coding: utf-8 -*-
import sys, runpy
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOL = r'tools\uivision\apply_rect.py'
def ar(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try: runpy.run_path(TOOL, run_name='__main__')
    except SystemExit: pass
    finally: sys.argv = old

docs, g, t, rows, root = A.layout(PREF, 3096, 1204)
pairs = []
# tab bar + buttons + labels
pairs += ['--set','7228299191644053991','--rect','32.5,118,408,47']
pairs += ['--set','8051803150203011570','--rect','32.5,118,408,47']
pairs += ['--set','4465811057516573414','--rect','32.5,118,408,47']
pairs += ['--set','5847482094272204642','--rect','32.5,118,216.7,47']
pairs += ['--set','1257031062135985645','--rect','97.5,128.5,120,30']
pairs += ['--set','5094567074237745639','--rect','235.8,118,217,47']
pairs += ['--set','6630034513373001681','--rect','300,128.5,120,30']
# device lists
pairs += ['--set','1781322279334312131','--rect','44.2,190,382,420']
pairs += ['--set','7891718448008471108','--rect','44.2,190,382,420']
# row templates (offset from 人员panel reference)
for row in ['6000000000038302005','6000000000323839005']:
    pairs += ['--set', row, '--rect', '44.2,190,382,32']
    for c in t[row]['children']:
        if rows[c]['name']=='ContentPanel':
            pairs += ['--set', c, '--rect', '44.2,190,382,32']
            for c2 in t[c]['children']:
                n2 = rows[c2]['name']
                if n2=='ArrowButton': pairs += ['--set', c2, '--rect', '88.8,185.8,55.3,32']
                elif n2=='chevron': pairs += ['--set', c2, '--rect', '107,197,20,10']
                elif n2=='Toggle':
                    pairs += ['--set', c2, '--rect', '75.5,196,19.1,19.1']
                    for c3 in t[c2]['children']:
                        pairs += ['--set', c3, '--rect', '75.5,196,19.1,19.1']
                elif n2=='Text': pairs += ['--set', c2, '--rect', '132.5,191,290,30']
ar([PREF] + pairs)
print('layout updated')
