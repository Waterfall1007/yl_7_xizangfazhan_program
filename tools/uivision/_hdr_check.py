# -*- coding: utf-8 -*-
"""Compare header bar vs title text vertical placement across modules."""
import io
import re

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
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


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')][:2]


owner, ap, size, kids = {}, {}, {}, {}
name = {i: dec(f(b, 'm_Name')) for i, (cls, b) in segs.items() if cls == 1}
for i, (cls, b) in segs.items():
    if cls == 224:
        owner[i] = gid(f(b, 'm_GameObject'))
        ap[i] = vec(f(b, 'm_AnchoredPosition'))
        size[i] = vec(f(b, 'm_SizeDelta'))
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        kids[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]

texts = {}
for i, (cls, b) in segs.items():
    if 'm_Text:' in b and 'm_FontData' in b:
        fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
        fdb = fd.group(1) if fd else ''
        texts[gid(f(b, 'm_GameObject'))] = (dec(f(b, 'm_Text')),
                                            int((re.search(r'm_FontSize: (\d+)', fdb) or [0, 16])[1]))

for rt in (1247260492479163340, 1247260492768694011, 7141359305152120105):
    print('==', name.get(owner.get(rt)))
    for c in kids.get(rt, []):
        nm = name.get(owner.get(c), '')
        go = owner.get(c)
        if nm.startswith('Image') or nm == '图标' or nm == '框体底':
            print('   %-12s ap=%s size=%s' % (nm, ap[c], size[c]))
        if go in texts and texts[go][0] and '统计' in texts[go][0] or (go in texts and '监测' in texts[go][0]):
            print('   TEXT %-16r ap=%s size=%s fs=%d' % (texts[go][0], ap[c], size[c], texts[go][1]))
