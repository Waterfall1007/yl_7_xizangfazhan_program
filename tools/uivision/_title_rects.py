# -*- coding: utf-8 -*-
"""Dump header title rects, their parents, and the reference module's bar."""
import io
import re

t = io.open(r'Assets\UIPerfabs\环境panel.prefab', encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', t))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
    segs[int(m.group(2))] = (int(m.group(1)), t[m.end():end])


def f(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if s is None:
        return ''
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


WANT = ('报警类型统计', '井下环境报警监测', '历史报警次数统计', '设备列表')
for i, (cls, b) in segs.items():
    if 'm_Text:' not in b or 'm_FontData' not in b:
        continue
    s = dec(f(b, 'm_Text'))
    if s not in WANT:
        continue
    go = gid(f(b, 'm_GameObject'))
    for r, (c2, b2) in segs.items():
        if c2 == 224 and gid(f(b2, 'm_GameObject')) == go:
            fa = re.search(r'm_Father: \{fileID: (-?\d+)\}', b2)
            par = int(fa.group(1)) if fa else 0
            print('%-10s comp=%-20d rt=%-20d parent=%-20d ap=%s size=%s'
                  % (s, i, r, par, f(b2, 'm_AnchoredPosition'), f(b2, 'm_SizeDelta')))
            if par in segs:
                b3 = segs[par][1]
                print('           parentGo=%d parentAp=%s parentSize=%s'
                      % (gid(f(b3, 'm_GameObject')), f(b3, 'm_AnchoredPosition'), f(b3, 'm_SizeDelta')))
