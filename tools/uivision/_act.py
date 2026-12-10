# -*- coding: utf-8 -*-
import re, io, codecs
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i + 1])] = (int(blocks[i]), blocks[i + 2])


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


want = ('井巷List (1)', '设备列表', 'tab条_井巷', 'tab条_设备', 'Changebuttons (1)',
        '井巷工程', '设备状态统计 (1)', '基站infos')
for fid, (cls, b) in docs.items():
    if cls != 1:
        continue
    nm = dec(field(b, 'm_Name'))
    if nm in want:
        print('%-22s go=%-22s m_IsActive=%s' % (nm, fid, field(b, 'm_IsActive')))
