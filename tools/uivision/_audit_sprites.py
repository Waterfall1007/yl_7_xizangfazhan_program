# -*- coding: utf-8 -*-
"""Audit every sprite guid an Image references in a prefab against its .meta textureType."""
import io, os, re, sys
ROOT = os.getcwd()
meta = {}
for dirpath, _dirs, files in os.walk(os.path.join(ROOT, 'Assets')):
    for f in files:
        if not f.endswith('.meta'): continue
        p = os.path.join(dirpath, f)
        try: t = io.open(p, encoding='utf-8', errors='replace').read()
        except Exception: continue
        g = re.search(r'^guid: ([0-9a-f]{32})', t, re.M)
        if not g: continue
        tt = re.search(r'textureType: (\d+)', t)
        meta[g.group(1)] = (p[:-5], int(tt.group(1)) if tt else None)

prefab = sys.argv[1]
raw = io.open(prefab, encoding='utf-8', errors='replace').read()
# image blocks: m_Sprite + m_GameObject
bad = {}
for m in re.finditer(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: (\d+)\}', raw):
    fid, guid, typ = m.group(1), m.group(2), m.group(3)
    if '00000000000000000000000000000000' == guid: continue
    info = meta.get(guid)
    if info is None:
        bad.setdefault(('MISSING_META', guid, '', typ), 0)
        bad[('MISSING_META', guid, '', typ)] += 1
    else:
        path, tt = info
        if tt != 8:
            key = ('NOT_SPRITE', guid, path, typ)
            bad[key] = bad.get(key, 0) + 1
for (kind, guid, path, typ), n in sorted(bad.items(), key=lambda kv: -kv[1]):
    print('%-11s x%-3d %s  textureType=%s  fileID/type=%s' % (kind, n, os.path.relpath(path, ROOT) if path else guid, 'n/a' if not path else '', typ))
print('total distinct problems:', len(bad))
