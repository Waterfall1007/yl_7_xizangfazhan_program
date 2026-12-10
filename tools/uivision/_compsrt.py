# -*- coding: utf-8 -*-
"""Inspect all components of given RectTransform ids."""
import io
import os
import re
import sys

P = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])

CLS = {1: 'GameObject', 4: 'Transform', 114: 'MonoBehaviour', 222: 'CanvasRenderer', 223: 'Canvas',
       224: 'RectTransform', 225: 'CanvasGroup'}

GUID2CS = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.cs.meta'):
            p = os.path.join(root, f[:-5])
            try:
                g = re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)
                GUID2CS[g] = os.path.basename(p)
            except Exception:
                pass
SPR = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.png.meta'):
            try:
                g = re.search(r'guid: (\w+)', io.open(os.path.join(root, f), encoding='utf-8').read()).group(1)
                SPR[g] = f[:-5]
            except Exception:
                pass


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if not s:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode().decode('unicode_escape') if '\\u' in s else s


for arg in sys.argv[1:]:
    rt = int(arg)
    cls, b = segs[rt]
    go = gid(field(b, 'm_GameObject'))
    gb = segs[go][1]
    print('=== RT %d  GO %d  name=%s  act=%s' % (rt, go, dec(field(gb, 'm_Name')), field(gb, 'm_IsActive')))
    for n in ('m_AnchorMin', 'm_AnchorMax', 'm_Pivot', 'm_AnchoredPosition', 'm_SizeDelta', 'm_LocalScale'):
        print('   %-20s %s' % (n, field(b, n)))
    for c in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', gb)]:
        ccls, cb = segs.get(c, (0, ''))
        if ccls == 224:
            continue
        nm = CLS.get(ccls, str(ccls))
        extra = []
        if ccls == 114:
            sp = field(cb, 'm_Script') or ''
            gm = re.search(r'guid: (\w+)', sp)
            nm = GUID2CS.get(gm.group(1), 'MonoB?') if gm else 'MonoB?'
            if 'm_Sprite' in cb:
                sg = re.search(r'guid: (\w+)', field(cb, 'm_Sprite') or '')
                extra.append('sprite=%s' % (SPR.get(sg.group(1)) if sg else None))
                extra.append('color=%s' % field(cb, 'm_Color'))
                extra.append('type=%s' % field(cb, 'm_Type'))
            if 'm_FontData' in cb:
                fd = cb[cb.index('m_FontData'):]
                extra.append('text=%r fs=%s al=%s' % (dec(field(fd, 'm_Text')), field(fd, 'm_FontSize'), field(fd, 'm_Alignment')))
        elif ccls == 222:
            extra.append('cColor=%s' % field(cb, 'm_Color'))
        print('   - %s %s' % (nm, ' '.join(extra)))
