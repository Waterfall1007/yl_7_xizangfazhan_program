# -*- coding: utf-8 -*-
"""Inspect the module logos and the candidate sprite metas."""
import io
import os
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
MODS = {'报警类型统计': 1247260492479163340,
        '井下环境报警监测': 1247260492768694011,
        '历史报警次数统计': 7141359305152120105}

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])


def f(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if s is None:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


owner, kids = {}, {}
for i, (cls, b) in segs.items():
    if cls == 224:
        owner[i] = gid(f(b, 'm_GameObject'))
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        kids[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]

name = {i: dec(f(b, 'm_Name')) for i, (cls, b) in segs.items() if cls == 1}

GUID2PATH = {}
for root, dd, fs in os.walk('Assets'):
    for x in fs:
        if x.endswith('.png.meta'):
            p = os.path.join(root, x[:-5])
            try:
                GUID2PATH[re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)] = p
            except Exception:
                pass

for label, rt in MODS.items():
    print('==', label, 'rt', rt)
    stack = [rt]
    while stack:
        n = stack.pop(0)
        nm = name.get(owner.get(n), '?')
        if '图标' in nm:
            go = owner[n]
            for i, (cls, b) in segs.items():
                if cls == 114 and gid(f(b, 'm_GameObject')) == go:
                    sp = f(b, 'm_Sprite') or ''
                    gm = re.search(r'guid: (\w+)', sp)
                    print('   图标 rt=%d go=%d comp=%d sprite=%s -> %s' % (
                        n, go, i, sp, GUID2PATH.get(gm.group(1)) if gm else None))
        stack.extend(kids.get(n, []))

print()
for p in [r'Assets\UI\安全集成平台_slices\监控设备状态统计.png',
          r'Assets\UI\安全集成平台_slices\监控设备状态统计 (1).png',
          r'Assets\UI\安全集成平台_slices\监控设备状态统计 (2).png']:
    if os.path.exists(p + '.meta'):
        t = io.open(p + '.meta', encoding='utf-8').read()
        g = re.search(r'guid: (\w+)', t).group(1)
        ids = re.findall(r'internalID: (-?\d+)', t)
        print(os.path.basename(p), 'guid', g, 'internalIDs', ids[:3])
    else:
        print('MISSING', p)
