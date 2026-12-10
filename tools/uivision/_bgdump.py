# -*- coding: utf-8 -*-
"""Dump the 环境panel layout: bg size and the modules under it."""
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(P, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])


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


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')][:2]


go_name, rt_owner, rt_children, rt_ap, rt_size = {}, {}, {}, {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_ap[sid] = vec(field(b, 'm_AnchoredPosition'))
        rt_size[sid] = vec(field(b, 'm_SizeDelta'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]


def show(rt, depth=0, maxdepth=3):
    for child in rt_children.get(rt, []):
        go = rt_owner.get(child)
        nm = go_name.get(go, '?')
        ap, sz = rt_ap[child], rt_size[child]
        print('%s%-26s ap(%8.2f,%8.2f) size(%7.1f,%7.1f)  top=%8.1f bottom=%8.1f' % (
            '  ' * depth, nm[:26], ap[0], ap[1], sz[0], sz[1],
            ap[1] + sz[1] / 2, ap[1] - sz[1] / 2))
        if depth < maxdepth:
            show(child, depth + 1, maxdepth)


# find Left/bg
for sid, (cls, b) in segs.items():
    if cls == 1 and go_name.get(sid) == 'bg':
        for c in re.findall(r'- component: \{fileID: (\d+)\}', b):
            if int(c) in rt_owner:
                print('bg rt', c, 'size', rt_size[int(c)])
                show(int(c))
                break
