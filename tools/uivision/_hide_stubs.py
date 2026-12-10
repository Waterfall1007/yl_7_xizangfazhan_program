# -*- coding: utf-8 -*-
"""Disable XCharts editor-time placeholder Text components, ONLY inside the three right modules."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_hide_stubs'
ROOTS = {1247260492479163340, 1247260492768694011, 7141359305152120105}
PLACEHOLDERS = {'RingChart', 'LineChart', 'Text', 'dgdf', 'asdas', 'ghg', 'fghfh', 'kkjghj'}

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
heads = [m.group(0) for m in ms]
ids = [int(m.group(2)) for m in ms]
bodies = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    bodies.append(txt[m.end():end])
idx = {i: k for k, i in enumerate(ids)}

owner, children, father = {}, {}, {}
for i, b in zip(ids, bodies):
    if not b.startswith('RectTransform:'):
        continue
    owner[i] = int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b).group(1))
    fm = re.search(r'm_Father: \{fileID: (-?\d+)\}', b)
    father[i] = int(fm.group(1)) if fm else 0
    seg = b.split('m_Children:')[1].split('m_Father')[0]
    children[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]

inside = set()
for root in ROOTS:
    stack = [root]
    while stack:
        n = stack.pop()
        inside.add(n)
        stack.extend(children.get(n, []))

targets = []
for i, b in zip(ids, bodies):
    if 'm_Text:' not in b or 'm_FontData' not in b:
        continue
    s = re.search(r'm_Text: (.*)', b).group(1).strip()
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    s = s.encode('latin-1', 'backslashreplace').decode('unicode_escape')
    go = int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b).group(1))
    rt = [r for r, o in owner.items() if o == go]
    if s.strip().strip("'\"").strip() in PLACEHOLDERS and rt and rt[0] in inside:
        targets.append((s, i))

print('placeholder text components inside right modules:', targets)
shutil.copy2(PREFAB, BACKUP)
for s, i in targets:
    k = idx[i]
    bodies[k], n = re.subn(r'\n  m_Enabled: 1', '\n  m_Enabled: 0', bodies[k], count=1)
    assert n == 1, i

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('disabled %d, segments %d, backup %s' % (len(targets), out.count('--- !u!'), BACKUP))

