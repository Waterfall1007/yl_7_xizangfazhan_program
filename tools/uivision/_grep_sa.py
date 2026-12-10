# -*- coding: utf-8 -*-
import glob
for p in glob.glob(r'Assets\Scripts\**\*.cs', recursive=True):
    try:
        raw = open(p,'rb').read()
        s = None
        for enc in ('utf-8-sig','gbk'):
            try: s = raw.decode(enc); break
            except Exception: pass
        if s is None: continue
    except Exception: continue
    lines = s.splitlines()
    hits = [i+1 for i,l in enumerate(lines) if 'SetActive(true)' in l.replace(' ','')]
    if hits:
        print(p, len(hits), hits[:8])
