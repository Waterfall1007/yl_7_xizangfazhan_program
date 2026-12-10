# -*- coding: utf-8 -*-
"""List every Text component in the stats module with its ids and font data."""
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
MODULE_RT = 7367648203282682310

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


go_name, rt_owner, rt_children, go_comp = {}, {}, {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_comp[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]


def walk(rt, depth=0):
    for child in rt_children.get(rt, []):
        go = rt_owner.get(child)
        name = go_name.get(go, '?')
        comps = go_comp.get(go, [])
        info = ''
        for c in comps:
            cls, b = segs.get(c, (0, ''))
            if cls == 114 and 'm_Text:' in b:
                fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
                fdb = fd.group(1) if fd else ''
                sz = re.search(r'm_FontSize: (\d+)', fdb)
                al = re.search(r'm_Alignment: (\d+)', fdb)
                info += ' TEXT id=%s fs=%s al=%s' % (c, sz.group(1) if sz else '?',
                                                     al.group(1) if al else '?')
        print('%s%-18s rt=%s%s' % ('  ' * depth, name, child, info))
        walk(child, depth + 1)


walk(MODULE_RT)
