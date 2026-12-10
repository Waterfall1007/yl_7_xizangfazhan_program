# -*- coding: utf-8 -*-
import sys, io, re
sys.path.insert(0, r'tools\uivision')
import apply_rect as A
PREF = r'Assets\UIPerfabs\环境panel.prefab'
_d, _g, t, rows, _r = A.layout(PREF, 3096, 1204)
cbt = [f for f in t if rows.get(f, {}).get('name') == 'Changebuttons (1)'][0]
p = t[cbt]['father']
order = list(t[p]['children'])
order.remove(cbt); order.append(cbt)
text = io.open(PREF, encoding='utf-8').read()
i = text.find('--- !u!224 &' + p + '\n')
if i < 0:
    i = text.find('--- !u!4 &' + p + '\n')
j = text.find('--- !u!', i + 10)
blk = text[i:j]
m = re.search(r'(  m_Children:\n)((?:  - \{fileID: \d+\}\n)*)', blk)
if not m:
    print('!! no children list'); sys.exit(1)
newblk = blk[:m.start(2)] + ''.join('  - {fileID: %s}\n' % k for k in order) + blk[m.end(2):]
text = text[:i] + newblk + text[j:]
io.open(PREF, 'w', encoding='utf-8', newline='\n').write(text)
print('reordered under', rows[p]['name'], '->', [rows[k]['name'] for k in order])
