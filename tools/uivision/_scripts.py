# -*- coding: utf-8 -*-
"""List MonoBehaviour scripts on a node and its children."""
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


go_name, go_comp = {}, {}
rt_owner, rt_children = {}, {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_comp[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]


def dump(rt, depth=0):
    for child in rt_children.get(rt, []):
        go = rt_owner.get(child)
        nm = go_name.get(go, '?')
        out = []
        for c in go_comp.get(go, []):
            cls, b = segs.get(c, (0, ''))
            if cls == 114:
                sp = field(b, 'm_Script') or ''
                gm = re.search(r'guid: (\w+)', sp)
                if not gm:
                    out.append('MonoB(no script)')
                    continue
                cs = GUID2CS.get(gm.group(1))
                if cs:
                    out.append(cs)
        if out:
            print('%s%-24s -> %s' % ('  ' * depth, nm[:24], ', '.join(out)))
        dump(child, depth + 1)


target = sys.argv[1]
for sid, (cls, b) in segs.items():
    if cls == 1 and go_name.get(sid) == target:
        for c in go_comp.get(sid, []):
            if int(c) in rt_owner:
                print('root:', target)
                dump(int(c))
                break
        break
