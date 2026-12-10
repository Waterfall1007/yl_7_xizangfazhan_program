# -*- coding: utf-8 -*-
import re, io, codecs, sys
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    segs.append((m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]))


def hid(h):
    return int(re.search(r'&(\d+)', h).group(1))


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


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


names = {}
for hdr, body in segs:
    if hdr.startswith('--- !u!1 &'):
        names[hid(hdr)] = dec(field(body, 'm_Name'))

TARGET = '设备状态统计 (1)'
gids = [g for g, n in names.items() if n == TARGET]
print('GOs named %s: %s' % (TARGET, gids))
for gid in gids:
    print('--- GO', gid)
    for hdr, body in segs:
        cls = int(re.search(r'!u!(\d+)', hdr).group(1))
        if cls == 1:
            continue
        if gid_of(field(body, 'm_GameObject')) != gid:
            continue
        print('   comp cls=%d id=%d' % (cls, hid(hdr)))
        for ln in body.splitlines():
            s = ln.strip()
            if any(k in s for k in ('m_Name:', 'm_Sprite:', 'm_Father:', 'm_Children', 'm_SizeDelta', 'm_AnchoredPosition', 'm_IsActive', 'm_Text:', 'm_Script:')):
                print('      ', s)
        m = re.search(r'm_Children:\n((?:  - \{fileID: -?\d+\}\n)+)', body)
        if m:
            print('       children ids:', re.findall(r'fileID: (-?\d+)', m.group(1)))
