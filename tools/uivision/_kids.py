# -*- coding: utf-8 -*-
"""Direct children of a node in 环境panel.prefab."""
import io
import re
import sys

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


go_name, rt_owner, rt_children, rt_ap, rt_size, rt_father = {}, {}, {}, {}, {}, {}
go_act = {}
for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_act[sid] = field(b, 'm_IsActive')
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_ap[sid] = vec(field(b, 'm_AnchoredPosition'))
        rt_size[sid] = vec(field(b, 'm_SizeDelta'))
        rt_father[sid] = gid(field(b, 'm_Father'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]

target = sys.argv[1] if len(sys.argv) > 1 else 'bg'
for sid, (cls, b) in segs.items():
    if cls == 1 and go_name.get(sid) == target:
        for c in re.findall(r'- component: \{fileID: (\d+)\}', b):
            if int(c) in rt_owner:
                rt = int(c)
                print('%s rt=%s size=(%.1f,%.1f)' % (target, rt, rt_size[rt][0], rt_size[rt][1]))
                for ch in rt_children.get(rt, []):
                    go = rt_owner.get(ch)
                    print('  %-24s rt=%-20s act=%s ap=(%8.2f,%8.2f) size=(%7.1f,%7.1f)' % (
                        go_name.get(go, '?')[:24], ch, go_act.get(go),
                        rt_ap[ch][0], rt_ap[ch][1], rt_size[ch][0], rt_size[ch][1]))
                break
