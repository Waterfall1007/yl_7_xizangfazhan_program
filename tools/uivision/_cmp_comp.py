# -*- coding: utf-8 -*-
import io, re, os, sys
idx = {}
for dp, _d, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.cs.meta'):
            p = os.path.join(dp, f)
            t = io.open(p, encoding='utf-8', errors='replace').read(200)
            m = re.search(r'^guid: ([0-9a-f]{32})', t, re.M)
            if m: idx[m.group(1)] = f[:-8]

GO_RE = re.compile(r'^--- !u!1 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', re.M)
COMP_RE = re.compile(r'^--- !u!114 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', re.M)

for pf, names in [
    (r'Assets\UIPerfabs\视频panel.prefab', ['Changebuttons', '视频列表', '井巷List', '井巷工程', '设备列表']),
    (r'Assets\UIPerfabs\环境panel.prefab', ['Changebuttons (1)', '设备列表', '井巷List (1)', '井巷工程']),
]:
    raw = io.open(pf, encoding='utf-8', errors='replace').read()
    comps = {m.group(1): m.group(2) for m in COMP_RE.finditer(raw)}
    print('===', os.path.basename(pf))
    for m in GO_RE.finditer(raw):
        nm = re.search(r'm_Name: (.*)', m.group(2))
        if not nm: continue
        name = nm.group(1).strip()
        if name not in names: continue
        ids = re.findall(r'component: \{fileID: (\d+)\}', m.group(2))
        out = []
        for cid in ids:
            body = comps.get(cid, '')
            sm = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]{32})', body)
            if sm:
                out.append(idx.get(sm.group(1), sm.group(1)[:8]))
            else:
                cls = re.search(r'^', body)
                out.append('builtin:' + ('Text' if 'm_FontData' in body else 'Image' if 'm_Sprite' in body else 'Rect' if 'm_AnchorMin' in body else '?'))
        print('  %-18s go=%s comps=%s' % (name, m.group(1), out))
