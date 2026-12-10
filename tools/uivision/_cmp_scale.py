# -*- coding: utf-8 -*-
import io, re
for p in (r'Assets\UIPerfabs\安全看板.prefab', r'Assets\UIPerfabs\视频panel.prefab'):
    s = io.open(p, encoding='utf-8').read()
    docs = re.split(r'(?m)^(?=--- !u!)', s)
    print('==', p)
    for d in docs:
        m = re.match(r'--- !u!224 &(\d+)', d)
        if not m:
            continue
        sc = re.search(r'(?m)^  m_LocalScale: \{x: ([-\d.e]+), y: ([-\d.e]+)', d)
        sz = re.search(r'(?m)^  m_SizeDelta: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', d)
        go = re.search(r'(?m)^  m_GameObject: \{fileID: (\d+)\}', d)
        if not sc:
            continue
        gid = go.group(1) if go else '?'
        nm = ''
        for d2 in docs:
            if d2.startswith('--- !u!1 &' + gid):
                nm = (re.search(r'(?m)^  m_Name: (.*)$', d2) or [None, ''])[1]
                break
        nm = nm.strip()
        if nm in ('videoitem', 'videoitem (1)', 'videoitem (2)', 'videoitem (3)', 'videos') or '5168\\u5C4F' in nm or '79FB\\u9664' in nm:
            print('   %-16s scale=(%s,%s) size=(%s,%s)' % (nm, sc.group(1), sc.group(2),
                  sz.group(1) if sz else '?', sz.group(2) if sz else '?'))
