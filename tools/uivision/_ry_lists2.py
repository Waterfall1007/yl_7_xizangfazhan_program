# -*- coding: utf-8 -*-
import sys, os, runpy, re, io
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOLS = r'tools\uivision'
def run(script, *a):
    sys.argv = [script] + [str(x) for x in a]
    try:
        runpy.run_path(os.path.join(TOOLS, script), run_name='__main__')
    except SystemExit as e:
        if e.code not in (0, None): print('!! step', script, 'exit', e.code)

def lay():
    return A.layout(PREF, 3096, 1204)

_d, _g, t, rows, _r = lay()
# locate Changebuttons (1)
cbt = [f for f in t if rows.get(f, {}).get('name') == 'Changebuttons (1)']
print('Changebuttons(1) transforms:', cbt)
cbt = cbt[0]
kids = [(k, rows[k]['name']) for k in t[cbt]['children']]
print(' kids:', kids)
for k, nm in kids:
    if nm in ('井巷工程', '设备列表'):
        run('swap_sprite.py', PREF, '--node', k, '--clear-sprite', '--alpha', '0', '--raycast', '1')

# move Changebuttons(1) to last child of father
_d, _g, t, rows, _r = lay()
p = t[cbt]['father']
order = list(t[p]['children'])
order.remove(cbt)
order.append(cbt)
text = io.open(PREF, encoding='utf-8').read()
m = re.search(r'(^--- !u!(?:224|4) &' + re.escape(p) + r'\n(?:.*\n)*?m_Children:\n)((?:  - \{fileID: \d+\}\n)*)', text, re.M)
if not m:
    print('!! children block not found for', p); sys.exit(1)
new = ''.join('  - {fileID: %s}\n' % k for k in order)
text = text[:m.start(2)] + new + text[m.end(2):]
io.open(PREF, 'w', encoding='utf-8', newline='\n').write(text)
print('reordered %s: %s' % (rows[p]['name'], [rows[k]['name'] for k in order]))
