# -*- coding: utf-8 -*-
"""Dump RingChart series/legend config and the decoration nodes."""
import io
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
t = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', t))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
    segs[int(m.group(2))] = (int(m.group(1)), t[m.end():end])


def dec(s):
    if s is None:
        return ''
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


name = {i: dec(re.search(r'\n  m_Name: ([^\n]*)', b).group(1)) for i, (c, b) in segs.items() if c == 1}

# find the RingChart MonoBehaviour (script RingChart.cs) and the series block
for i, (cls, b) in segs.items():
    if cls != 114:
        continue
    if 'm_Series:' not in b:
        continue
    go = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b)
    print('=== comp', i, 'go', go.group(1) if go else '?', name.get(int(go.group(1))) if go else '')
    for key in ('m_Center:', 'm_Radius:', 'm_Orient:', 'm_Align:', 'm_Right:', 'm_Left:', 'm_Top:',
                'm_Bottom:', 'm_ItemWidth:', 'm_ItemHeight:', 'm_ItemGap:', 'm_TextStyle:', 'm_Show:',
                'm_RadiusGap:', 'm_RoseType:', 'm_SeriesCount:'):
        for mm in re.finditer(r'\n(\s*)' + key + r' ([^\n]*)', b):
            print('   %s %s' % (key, mm.group(2).strip()))
    # series blocks
    for sm in re.finditer(r'\n    - m_Index: (\d+)\n', b):
        start = sm.start()
        chunk = b[start:start + 3000]
        cen = re.search(r'\n      m_Center: ([^\n]*)', chunk)
        rad = re.search(r'\n      m_Radius: ([^\n]*)', chunk)
        nm = re.search(r'\n      m_Name: ([^\n]*)', chunk)
        typ = re.search(r'\n      m_Type: (\d+)', chunk)
        print('  serie idx', sm.group(1), 'type', typ.group(1) if typ else '?',
              'name', dec(nm.group(1)) if nm else '?',
              'center', cen.group(1).strip() if cen else '-',
              'radius', rad.group(1).strip() if rad else '-')
    print()

print('=== decorations ===')
for i, (cls, b) in segs.items():
    if cls == 1 and name.get(i) in ('Image (2)', 'Image (3)', 'RingChart', 'background'):
        pass
for i, (cls, b) in segs.items():
    if cls != 114:
        continue
    go = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b)
    if not go:
        continue
    nm = name.get(int(go.group(1)))
    if nm in ('Image (2)', 'Image (3)'):
        sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', b)
        print(nm, 'comp', i, 'sprite', sp.group(1) if sp else 'none', sp.group(2)[:8] if sp else '')
    if 'DOTweenAnimation' in b or (re.search(r'm_Script: \{fileID: 11500000, guid: ([0-9a-f]+)', b) or [None, ''])[1].startswith('d9'):
        pass
