# -*- coding: utf-8 -*-
"""Recursive subtree dump with correct name decoding and text lookup."""
import codecs
import io
import re
import sys

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
order = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])
    order.append(int(m.group(2)))


def dec(n):
    try:
        s = codecs.decode(n, 'unicode_escape')
    except Exception:
        return n
    try:
        return s.encode('latin-1').decode('utf-8')
    except Exception:
        return s


def name(go):
    return dec(re.search(r'm_Name: (.*)', segs[go][1]).group(1).strip())


def gof(rt):
    return int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', segs[rt][1]).group(1))


def comps(go):
    return [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[go][1])]


def kids(rt):
    b = segs[rt][1]
    if 'm_Children:' not in b:
        return []
    seg = b.split('m_Children:')[1].split('m_Father')[0]
    return [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg)]


def text_of(go):
    for cc in comps(go):
        cls, b = segs[cc]
        if 'm_FontData' in b:
            t = re.search(r'm_Text: (.*)', b).group(1).strip()
            fs = re.search(r'm_FontSize: (\d+)', b)
            al = re.search(r'm_Alignment: (\d+)', b)
            return '%s fs=%s al=%s' % (dec(t.strip('"')), fs.group(1) if fs else '?',
                                       al.group(1) if al else '?')
    return ''


def sprite_of(go):
    for cc in comps(go):
        cls, b = segs[cc]
        if 'm_Sprite: {fileID:' in b:
            g = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]+)', b)
            a = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', b)
            return 'img=%s a=%s' % (g.group(1)[:8] if g else '0', a.group(4) if a else '?')
    return ''


def walk(rt, d, maxd):
    go = gof(rt)
    b = segs[rt][1]
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', b)
    sd = re.search(r'm_SizeDelta: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', b)
    am = re.search(r'm_AnchorMin: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', b)
    aM = re.search(r'm_AnchorMax: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', b)
    act = re.search(r'm_IsActive: (\d)', segs[go][1])
    line = '%s[rt %d go %d] %r act=%s ap(%s,%s) sd(%s,%s) anchor(%s..%s,%s..%s) %s %s' % (
        '  ' * d, rt, go, name(go),
        act.group(1) if act else '?',
        ap.group(1) if ap else '?', ap.group(2) if ap else '?',
        sd.group(1) if sd else '?', sd.group(2) if sd else '?',
        am.group(1) if am else '?', aM.group(1) if aM else '?',
        am.group(2) if am else '?', aM.group(2) if aM else '?',
        text_of(go), sprite_of(go))
    print(line)
    if d >= maxd:
        return
    for c in kids(rt):
        walk(c, d + 1, maxd)


if __name__ == '__main__':
    start = int(sys.argv[1])
    depth = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    if start == 0:
        for rt in order:
            b = segs[rt][1]
            if b.startswith('RectTransform:') and 'm_Father: {fileID: 0}' in b:
                walk(rt, 0, depth)
    else:
        walk(start, 0, depth)
