# -*- coding: utf-8 -*-
"""Root cause: the RingChart GameObject carries localScale 1.5, so XCharts' local-unit layout
(pie centre + radius + legend offsets) is magnified 1.5x -> pie drifts off the decoration centre
and the legend text is pushed outside the frame. Reset the scale and restore design values."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_pie_scale'
RING_RT = 1247260491505665652
RING = 1247260491505665654

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
heads = [txt[m.start():m.end()] for m in ms]
bodies = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    bodies.append(txt[m.end():end])
idx = {int(m.group(2)): k for k, m in enumerate(ms)}
shutil.copyfile(PREFAB, BACKUP)


def edit(seg_id, fn):
    k = idx[seg_id]
    new = fn(bodies[k])
    assert new != bodies[k], 'no change for %d' % seg_id
    bodies[k] = new


def set_list(body, key, vals, indent='      '):
    pat = re.compile(r'(\n' + indent + key + r':\n)((?:' + indent + r'- [^\n]*\n)+)')
    m = pat.search(body)
    assert m, 'list %s not found' % key
    return body[:m.start()] + m.group(1) + ''.join(indent + '- %s\n' % v for v in vals) + body[m.end():]


edit(RING_RT, lambda b: re.sub(r'm_LocalScale: \{x: [-\d.]+, y: [-\d.]+, z: [-\d.]+\}',
                               'm_LocalScale: {x: 1, y: 1, z: 1}', b, count=1))
edit(RING, lambda b: set_list(b, 'm_Center', ['0.357', '0.4909']))
edit(RING, lambda b: set_list(b, 'm_Radius', ['0.2', '0.27']))

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
assert out.startswith('%YAML 1.1')
assert out.count('--- !u!') == txt.count('--- !u!')
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('segments', len(ms))

for sid, label in ((RING_RT, 'RING_RT'), (RING, 'RING')):
    b = bodies[idx[sid]]
    sc = re.search(r'm_LocalScale: \{[^}]*\}', b)
    print(label, sc.group(0) if sc else '-')
    for key in ('m_Center', 'm_Radius'):
        m = re.search(r'\n      ' + key + r':\n((?:      - [^\n]*\n)+)', b)
        if m:
            print(' ', key, [x.strip('- ').strip() for x in m.group(1).strip().split('\n')])
