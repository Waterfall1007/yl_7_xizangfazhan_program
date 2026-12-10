# -*- coding: utf-8 -*-
"""Dump ButtonManager wiring (sprites + persistent SetActive targets) for tab buttons."""
import re, io, codecs, sys

PREFAB = sys.argv[1] if len(sys.argv) > 1 else r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
blocks = re.split(r'^--- !u!(\d+) &(\d+)', txt, flags=re.M)
docs = {}
for i in range(1, len(blocks), 3):
    docs[int(blocks[i + 1])] = (int(blocks[i]), blocks[i + 2])


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def field(body, name):
    m = re.search(r'\n  ' + name + r': (.*)', body)
    return m.group(1).strip() if m else None


def dec(nm):
    if nm is None:
        return None
    if nm.startswith('"') and nm.endswith('"'):
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


go = {}
for fid, (cls, body) in docs.items():
    if cls == 1:
        go[fid] = dec(field(body, 'm_Name'))

father = {}
for fid, (cls, body) in docs.items():
    if cls in (4, 224):
        g = gid_of(field(body, 'm_GameObject'))
        f = gid_of(field(body, 'm_Father'))
        if g:
            father[g] = f


def path(g):
    out, cur, seen = [], g, set()
    while cur in go and cur not in seen:
        seen.add(cur)
        out.append(go[cur])
        cur = father.get(cur)
    return '/'.join(reversed(out))


WANT = ('井巷工程', '设备列表', '人员列表')
targets = [gid for gid, nm in go.items() if nm in WANT]

for gid in targets:
    print('###', path(gid), '(go %d)' % gid)
    for fid, (cls, body) in docs.items():
        if gid_of(field(body, 'm_GameObject')) != gid:
            continue
        if 'onSelectUI' not in body and 'onSelectEvent' not in body:
            continue
        print('  -- comp %d (cls %d)' % (fid, cls))
        for ln in body.splitlines():
            s = ln.strip()
            if any(k in s for k in ('onSelectUI:', 'onDeselectUI:', 'onClickUI:',
                                    'isSelectedState:', 'onSelectEvent:', 'onDeselectEvent:')):
                print('     ', s)
        # persistent calls
        for m in re.finditer(r'(onSelectEvent|onDeselectEvent|m_OnClick):\n((?:.|\n)*?)(?=\n  \w|\Z)', body):
            name, blk = m.group(1), m.group(2)
            calls = re.findall(
                r'm_Target: \{fileID: (-?\d+)\}.*?m_MethodName: (\w*).*?m_IntArgument: (-?\d+).*?m_BoolArgument: (\d)',
                blk, flags=re.S)
            if calls:
                print('      %s ->' % name)
                for tg, meth, ia, ba in calls:
                    print('         %s.%s(int=%s, bool=%s)' % (go.get(int(tg), tg), meth, ia, ba))
    print()
