# -*- coding: utf-8 -*-
r"""对比两个 prefab 里 ArrowButton 的缩放/子节点/Image sprite，用于把视频panel 的箭头样式对齐安全看板。"""
import io
import re
import sys

sys.path.insert(0, r'tools\uivision')

IDX = {}
try:
    import json
    IDX = json.load(io.open(r'tools\uivision\out\guid_index.json', encoding='utf-8-sig'))
except Exception as e:
    print('guid_index 读取失败:', e)


def docs(path):
    s = io.open(path, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    parts = s.split('\n--- ')
    out = []
    for i, p in enumerate(parts):
        p = p if i == 0 else '--- ' + p
        m = re.match(r'--- !u!(\d+) &(\d+)', p.strip())
        if m:
            out.append((m.group(1), m.group(2), p))
    return out


def field(block, name, default='?'):
    m = re.search(r'(?m)^\s*%s:\s*(.+)$' % re.escape(name), block)
    return m.group(1).strip() if m else default


def walk(path, go_name):
    ds = docs(path)
    go = None
    for cls, fid, b in ds:
        if cls == '1' and field(b, 'm_Name', '').strip('"') == go_name:
            go = (fid, b)
            break
    if not go:
        print('  %s: 没找到 GO %s' % (path, go_name))
        return
    gofid, gb = go
    comps = re.findall(r'component: \{fileID: (\d+)\}', gb)
    print('== %s :: %s (GO %s)' % (path.split('\\')[-1], go_name, gofid))
    rt = None
    for c in comps:
        for cls, fid, b in ds:
            if fid == c and cls == '224':
                rt = (fid, b)
    if rt:
        print('   RT %s  scale=%s  size=%s  pos=%s  anchor=%s-%s pivot=%s' % (
            rt[0], field(rt[1], 'm_LocalScale'), field(rt[1], 'm_SizeDelta'),
            field(rt[1], 'm_AnchoredPosition'), field(rt[1], 'm_AnchorMin'),
            field(rt[1], 'm_AnchorMax'), field(rt[1], 'm_Pivot')))
        children = re.findall(r'- \{fileID: (\d+)\}', rt[1])
        print('   子 RT:', children)
        for ch in children:
            for cls, fid, b in ds:
                if fid == ch and cls == '224':
                    # 找该 RT 对应的 GO 名字
                    nm = '?'
                    for cls2, fid2, b2 in ds:
                        if cls2 == '4' and field(b2, 'm_GameObject', '') == '{fileID: %s}' % gofid:
                            pass
                    print('     - %s scale=%s size=%s pos=%s anchor=%s-%s' % (
                        fid, field(b, 'm_LocalScale'), field(b, 'm_SizeDelta'),
                        field(b, 'm_AnchoredPosition'), field(b, 'm_AnchorMin'), field(b, 'm_AnchorMax')))
    for c in comps:
        for cls, fid, b in ds:
            if fid == c and cls == '114':
                sp = field(b, 'm_Sprite')
                m = re.search(r'guid: (\w+)', sp)
                g = m.group(1) if m else None
                print('   Image %s sprite=%s -> %s  color=%s' % (
                    fid, g, IDX.get(g, '?') if g else '(none)', field(b, 'm_Color')))


for p in [r'Assets\UIPerfabs\安全看板.prefab', r'Assets\UIPerfabs\视频panel.prefab']:
    walk(p, 'ArrowButton')
    walk(p, '\\u7BAD\\u5934')
    walk(p, 'chevron')
    print('')
