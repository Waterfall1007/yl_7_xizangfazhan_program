# -*- coding: utf-8 -*-
import re, io
p = r'Assets\UIPerfabs\环境panel.prefab'
txt = io.open(p, encoding='utf-8', errors='replace').read()
m = re.search(r'--- !u!114 &1285184101043019996\n(.*?)(?=\n--- )', txt, flags=re.S)
print(m.group(1) if m else 'not found')
