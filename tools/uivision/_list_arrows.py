# -*- coding: utf-8 -*-
r"""列出 视频panel.prefab 里所有 ArrowButton 及其缩放/尺寸/子节点/sprite，定位井巷行模板那一个。"""
import io
import json
import re
import sys

P = r'Assets\UIPerfabs\视频panel.prefab'
IDX = json.load(io.open(r'tools\uivision\out\guid_index.json', encoding='utf-8-sig'))


def docs(path):
    s = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    parts = s.split('\n--- ')
    out = {}
    for i, p in enumerate(parts):
        p = p if i == 0 else '--- ' + p
        m = re.match(r'--- !u!(\d+) &(\d+)', p.strip())
        if m:
            out[m.group(2)] = (m.group(1), p)
    return out


D = docs(P)


def f(block, name, default='?'):
    m = re.search(r'(?m)^\s*%s:\s*(.+)$' % re.escape(name), block)
    return m.group(1).strip() if m else default


def go_name(gofid):
    if gofid in D and D[gofid][0] == '1':
        return f(D[gofid][1], 'm_Name', '').strip('"')
    return '?'


# GO -> 组件列表
for fid, (cls, b) in D.items():
    if cls != '1':
        continue
    nm = f(b, 'm_Name', '').strip('"')
    if nm not in ('ArrowButton',):
        continue
    comps = re.findall(r'component: \{fileID: (\d+)\}', b)
    rt = None
    for c in comps:
        if c in D and D[c][0] == '224':
            rt = (c, D[c][1])
    print('== GO %s %s  (父=%s)' % (fid, nm, f(b, 'm_Father', '')))
    if not rt:
        continue
    rtfid, rb = rt
    print('   RT %s scale=%s size=%s pos=%s' % (rtfid, f(rb, 'm_LocalScale'), f(rb, 'm_SizeDelta'), f(rb, 'm_AnchoredPosition')))
    father = f(rb, 'm_Father', '')
    print('   RT 父 = %s' % father)
    kids = re.findall(r'- \{fileID: (\d+)\}', rb)
    print('   子 RT: %s' % kids)
    for k in kids:
        if k in D:
            kb = D[k][1]
            # 找这个 RT 所属 GO
            owner = '?'
            for gid, (gc, gb) in D.items():
                if gc == '1' and ('{fileID: %s}' % k) in gb:
                    owner = f(gb, 'm_Name', '').strip('"')
                    break
            print('     - %s [%s] scale=%s size=%s pos=%s' % (k, owner, f(kb, 'm_LocalScale'), f(kb, 'm_SizeDelta'), f(kb, 'm_AnchoredPosition')))
    for c in comps:
        if c in D and D[c][0] == '114':
            ib = D[c][1]
            sp = f(ib, 'm_Sprite')
            m = re.search(r'guid: (\w+)', sp)
            g = m.group(1) if m else None
            print('   Image %s sprite=%s -> %s color=%s' % (c, g, IDX.get(g, '?') if g else '(none)', f(ib, 'm_Color')))
    print('')
