# -*- coding: utf-8 -*-
import re
for pref in [r'Assets\UIPerfabs\环境panel.prefab', r'Assets\UIPerfabs\视频panel.prefab']:
    raw = open(pref, encoding='utf-8', errors='replace').read()
    print('==' + pref.split('\\')[-1])
    for blk in re.split(r'(?m)^(?=--- !u!)', raw):
        if 'guid: 7c6afda6' not in blk:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
        gname = ''
        if go:
            i = raw.find('--- !u!1 &' + go.group(1))
            gname = re.search(r'm_Name: (.*)', raw[i:i+900]).group(1)
        sel = re.search(r'onSelectUI: \{fileID: (\d+), guid: (\w+)', blk)
        des = re.search(r'onDeselectUI: \{fileID: (\d+), guid: (\w+)', blk)
        st = re.search(r'isSelectedState: (\d)', blk)
        print('  %-10s state=%s onSelect=%s onDeselect=%s' % (gname, st.group(1) if st else '-', sel.group(2)[:8] if sel else 'none', des.group(2)[:8] if des else 'none'))
