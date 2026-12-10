# -*- coding: utf-8 -*-
"""Inspect env panel tab structure: module activation, tab bar sprites, label rects."""
import re, codecs, sys

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = open(P, encoding='utf-8', errors='replace').read()
gob = re.findall(r'--- !u!1 &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}


def dec(n):
    n = n.strip()
    if n.startswith('"') and n.endswith('"') and len(n) > 1:
        n = n[1:-1]
        try:
            n = codecs.decode(n, 'unicode_escape')
        except Exception:
            pass
    return n


def name_of_go(gid):
    for bid, b in gob:
        if bid == gid:
            return dec(re.search(r'm_Name: (.*)', b).group(1))
    return '?'


def go_name_by_transform(tr):
    b = byid.get(tr)
    if not b:
        return '?'
    m = re.search(r'm_GameObject: \{fileID: (\d+)\}', b[1])
    return name_of_go(m.group(1)) if m else '?'


targets = {'设备列表', '井巷List (1)', 'DeviceList', 'tab条_设备', 'tab条_井巷',
           'Changebuttons (1)', '左半', '井巷工程'}
print('=== GameObject activation ===')
for bid, b in gob:
    n = dec(re.search(r'm_Name: (.*)', b).group(1))
    if n in targets:
        act = re.search(r'm_IsActive: (\d)', b).group(1)
        print('%-14s act=%s  id=%s' % (n, act, bid))

print('\n=== tab bar / Changebuttons images (sprite guid) ===')
GUIDS = {'99789c8605e7382e8a9cc75c5d53e26c': '井巷工程.png(左亮)',
         '536863db914b7db1e041b43386e7bb4c': '设备列表.png(右亮)'}
for bid, b in gob:
    n = dec(re.search(r'm_Name: (.*)', b).group(1))
    if n in targets:
        comps = re.findall(r'component: \{fileID: (\d+)\}', b)
        for c in comps:
            cb = byid.get(c)
            if cb and cb[0] == '114':
                sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)', cb[1])
                if sp:
                    g = sp.group(2)
                    print('%-14s sprite=%s' % (n, GUIDS.get(g, g)))

print('\n=== text labels under tab area (name, x, y, w, h) ===')
for bid, b in gob:
    n = dec(re.search(r'm_Name: (.*)', b).group(1))
    if n.startswith('Text') or n.startswith('Label') or n == 'Text (Legacy)':
        comps = re.findall(r'component: \{fileID: (\d+)\}', b)
        for c in comps:
            cb = byid.get(c)
            if cb and cb[0] in ('114', '222', '223'):  # Text/RectTransform-ish
                ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', cb[1])
                sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', cb[1])
                txt = re.search(r'm_Text: (.*)', cb[1])
                if ap and sd:
                    cx = float(ap.group(1)) + float(sd.group(1)) / 2
                    t = dec(txt.group(1)) if txt else ''
                    if 200 < cx < 480 or '井巷' in t or '设备' in t:
                        print('%-16s cx=%.1f y=%.1f w=%s h=%s  text=%r' %
                              (n, cx, float(ap.group(2)), sd.group(1), sd.group(2), t[:12]))
