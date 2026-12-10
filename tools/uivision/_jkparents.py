# -*- coding: utf-8 -*-
"""Print each target node's current rect + parent, to order parent/child apply_rect passes."""
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

path = r'Assets\UIPerfabs\人员panel.prefab'

ids = [
    ('mod1_框体底', '6099343473099562088'),
    ('mod1_bar', '1432821833277005384'),
    ('mod1_icon', '1817308115115566843'),
    ('mod1_title', '2678233951449631719'),
    ('mod1_card1', '3375962884724999206'),
    ('mod1_card2', '1472906731118810987'),
    ('mod1_labels', '3325978107235899537'),
    ('mod1_values', '5523128787025291125'),
    ('mod1_effect', '6241958059165378387'),
    ('mod1_card1_photo', '7587328291140964229'),
    ('mod1_card2_photo', '3558345256773761654'),
    ('mod1_gate1_txt', '157854463755593175'),
    ('mod1_gate2_txt', '8935710237965460419'),
    ('mod2_框体底', '8503649088081522314'),
    ('mod2_bar', '6999220388376413600'),
    ('mod2_icon', '4564162862188422366'),
    ('mod2_title', '1465002818733675414'),
    ('mod2_band', '8890505561898337237'),
    ('mod2_header', '2853774792672486041'),
    ('mod2_scroll', '1516959924514863288'),
    ('mod2_content', '9200642057342441174'),
    ('mod2_rowtpl', '4136549044977737496'),
    ('mod2_cell_card', '5362443242597876984'),
    ('mod2_cell_name', '5753253330307984380'),
    ('mod2_cell_dept', '167782571475192934'),
    ('mod2_cell_time', '1184835161663877358'),
    ('mod2_cell_type', '8370498304313251551'),
]

docs, gos, trs, rows, root = A.layout(path, 3096, 1204)
for label, tid in ids:
    r = rows.get(tid)
    if r is None:
        print('%-18s MISSING %s' % (label, tid))
        continue
    x, y, w, h = r['rect']
    par = r.get('parent') or '-'
    pname = rows[par]['name'] if par in rows else '?'
    print('%-18s rect=(%8.1f,%8.1f,%7.1f,%7.1f)  parent=%-20s %s' % (
        label, x, y, w, h, par, pname))
