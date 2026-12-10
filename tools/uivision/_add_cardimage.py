# -*- coding: utf-8 -*-
"""Add the 数量装饰@2x.png Image component to the three count cards that lack it."""
import re, io, shutil, os

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_cardimage'
SRC_COMP = 4620189591771863650          # Image on the 风速 card
TARGETS = [3746006346201653300, 7306760493615942760, 9056701731729850294]

if not os.path.exists(BACKUP):
    shutil.copy2(PREFAB, BACKUP)

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [(m.group(0), m.end(), ms[k + 1].start() if k + 1 < len(ms) else len(txt), int(m.group(1)), int(m.group(2)))
        for k, m in enumerate(ms)]
by_id = {s[4]: s for s in segs}

src_hdr, src_start, src_end, _, _ = by_id[SRC_COMP]
src_body = txt[src_start:src_end]
assert '091f4249e1c4a074bb2e382413452f33' in src_body, 'source sprite mismatch'

new_segments = []
added = []
base = 7000000000000000000
for k, go in enumerate(TARGETS):
    nid = base + k
    body = re.sub(r'(m_GameObject: \{fileID: )-?\d+(\})', r'\g<1>%d\g<2>' % go, src_body, count=1)
    new_segments.append('--- !u!114 &%d\n' % nid + body.lstrip('\n'))
    added.append((go, nid))

out = txt
for go, nid in added:
    # add component reference to the GameObject's m_Component list
    gs = [s for s in segs if s[3] == 1 and ('m_GameObject' not in txt[s[1]:s[2]] or True)]
    m = re.search(r'--- !u!1 &%d\n' % go, out)
    assert m, go
    end_of_go = out.find('--- !u!', m.end())
    go_seg = out[m.end():end_of_go]
    if 'm_Component:' in go_seg:
        new_go_seg = re.sub(r'(m_Component:\n(?:  - component: \{fileID: -?\d+\}\n)+)',
                            lambda mm: mm.group(1) + '  - component: {fileID: %d}\n' % nid, go_seg, count=1)
    else:
        new_go_seg = go_seg.replace('m_Component:\n', 'm_Component:\n  - component: {fileID: %d}\n' % nid, 1)
    assert new_go_seg != go_seg, 'failed to patch component list for %d' % go
    out = out[:m.end()] + new_go_seg + out[end_of_go:]

if not out.endswith('\n'):
    out += '\n'
out += '\n'.join(new_segments)

io.open(PREFAB, 'w', encoding='utf-8', newline='').write(out)
print('added Image components:', added)
