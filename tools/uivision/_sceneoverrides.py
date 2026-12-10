# -*- coding: utf-8 -*-
"""Check scene-side PrefabInstance overrides for a prefab guid."""
import io, re, sys, glob, os

G = '0c06cc66992078545a43820f9d4a1683'   # 环境panel.prefab
scenes = glob.glob(os.path.join('Assets', '**', '*.unity'), recursive=True)
for sc in scenes:
    raw = io.open(sc, encoding='utf-8', errors='replace').read()
    if G not in raw:
        continue
    hits = 0
    for m in re.finditer(r'--- !u!1001 &(\d+)\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
        b = m.group(2)
        if 'guid: ' + G not in b:
            continue
        hits += 1
        mods = re.findall(r'propertyPath: (\w+)', b)
        print('%s  inst=%s  modifications=%d  %s' % (os.path.basename(sc), m.group(1), len(mods), mods))
        for mm in re.finditer(r'target: \{fileID: (\d+), guid: ' + G + r'[^}]*\}\n\s+propertyPath: (m_IsActive|m_Name)\n\s+value: ([^\n]+)', b):
            print('     override', mm.group(2), 'on', mm.group(1), '->', mm.group(3))
        # also report nested prefab instances count
        print('     nested PrefabInstances in block:', len(re.findall(r'--- !u!1001', b)))
    if hits == 0:
        print('%s  (guid present but no PrefabInstance block)' % os.path.basename(sc))
