# -*- coding: utf-8 -*-
import sys, os, runpy, re, shutil, datetime, io
sys.path.insert(0, r'tools\uivision')
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOLS = r'tools\uivision'
def run(script, *a):
    sys.argv = [script] + [str(x) for x in a]
    try:
        runpy.run_path(os.path.join(TOOLS, script), run_name='__main__')
    except SystemExit as e:
        if e.code not in (0, None):
            print('!! step', script, 'exit', e.code)

def layout():
    import apply_rect as A
    return A.layout(PREF, 3096, 1204)

MOD_DEV = '4558556250530731692'
MOD_JH  = '1004356826531810907'
IMG_DEV = '4667762525363619822'
NODATA_DEV = '8995908799427117614'
NODATA_JH = '5252827536604874033'

def nkids(tr):
    return len(layout()[2][tr]['children'])

def find(parent, name):
    _d, _g, t, rows, _r = layout()
    for c in t[parent]['children']:
        if rows[c]['name'] == name:
            return c
    return None

shutil.copy2(PREF, os.path.join(r'_backups\uivision', '环境panel.prefab.listmods.%s' % datetime.datetime.now().strftime('%H%M%S')))

# ---- 1) clone tab bars + 井巷 card ----
if find(MOD_DEV, 'tab条_设备') is None: run('clone_node.py', PREF, '--template', '4667762525363619822', '--parent', '4558556250530731692', '--name', 'tab条_设备', '--index', nkids(MOD_DEV), '--raycast', '0')
if find(MOD_JH, 'tab条_井巷') is None: run('clone_node.py', PREF, '--template', '1469052477892370577', '--parent', '1004356826531810907', '--name', 'tab条_井巷', '--index', nkids(MOD_JH), '--raycast', '0')
if find(MOD_JH, '框体底') is None: run('clone_node.py', PREF, '--template', '1469052477892370577', '--parent', '1004356826531810907', '--name', '框体底', '--index', '0', '--raycast', '1')

tab_dev = find(MOD_DEV, 'tab条_设备')
tab_jh = find(MOD_JH, 'tab条_井巷')
card_jh = find(MOD_JH, '框体底')
print('new ids:', tab_dev, tab_jh, card_jh)

# ---- 2) rects + activation ----
run('apply_rect.py', PREF,
    '--set', tab_dev, '--rect', '29.2,123.3,408,47',
    '--set', tab_jh, '--rect', '29.2,123.3,408,47',
    '--set', card_jh, '--rect', '30.2,165,410.3,460',
    '--set', IMG_DEV, '--rect', '27.4,173,390,62',
    '--active', IMG_DEV + '=1',
    '--active', NODATA_DEV + '=1',
    '--active', NODATA_JH + '=1')

# ---- 3) sprites ----
G_CARD = 'f9607fe817113ef408ba6c941d11945f'
G_TABDEV = '99789c8605e7382e8a9cc75c5d53e26c'
G_TABJH = '536863db914b7db1e041b43386e7bb4c'
run('swap_sprite.py', PREF, '--node', '2824491451079264857', '--node', card_jh, '--guid', G_CARD, '--preserve-aspect', '0')
run('swap_sprite.py', PREF, '--node', tab_dev, '--guid', G_TABDEV, '--preserve-aspect', '0', '--raycast', '0')
run('swap_sprite.py', PREF, '--node', tab_jh, '--guid', G_TABJH, '--preserve-aspect', '0', '--raycast', '0')

# ---- 4) clear base tab images on Changebuttons(1) buttons, keep clickable ----
cb = '5820534698661450708'
kids = layout()[2][cb]['children']
print('Changebuttons(1) kids', [(k, layout()[3][k]['name']) for k in kids])
for k in kids:
    if layout()[3][k]['name'] in ('井巷工程', '设备列表'):
        run('swap_sprite.py', PREF, '--node', k, '--clear-sprite', '--alpha', '0', '--raycast', '1')

# ---- 5) move Changebuttons(1) to last child of its father ----
text = io.open(PREF, encoding='utf-8').read()
_d, _g, t, rows, _r = layout()
p = t[cb]['father']
kids = list(t[p]['children'])
kids.remove(cb); kids.append(cb)
block = re.search(r'(^--- !u!(?:224|4) &' + p + r'\n(?:.*\n)*?)(m_Children:\n)((?:  - \{fileID: \d+\}\n)*)', text, re.M)
new_children = ''.join('  - {fileID: %s}\n' % k for k in kids)
text = text[:block.start(3)] + new_children + text[block.end(3):]
io.open(PREF, 'w', encoding='utf-8', newline='\n').write(text)
print('reordered', rows[p]['name'], '-> Changebuttons(1) last')



