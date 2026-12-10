# -*- coding: utf-8 -*-
import glob, io
for p in glob.glob(r'Assets\Scripts\**\*.cs', recursive=True):
    try:
        raw=open(p,'rb').read()
        for enc in ('utf-8-sig','gbk'):
            try:
                s=raw.decode(enc); break
            except Exception: s=None
        if not s: continue
    except Exception: continue
    if ('设备列表' in s or '井巷' in s) and 'SetActive' in s:
        hits=[i+1 for i,l in enumerate(s.splitlines()) if ('设备列表' in l or '井巷' in l or 'SetActive' in l)]
        print(p, hits[:12])
