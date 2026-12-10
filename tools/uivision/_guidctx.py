# -*- coding: utf-8 -*-
"""Show context around a prefab guid inside scene files."""
import io, re, glob, os, sys

G = sys.argv[1] if len(sys.argv) > 1 else '0c06cc66992078545a43820f9d4a1683'
for sc in glob.glob(os.path.join('Assets', '**', '*.unity'), recursive=True) + \
          glob.glob(os.path.join('Assets', '**', '*.prefab'), recursive=True):
    raw = io.open(sc, encoding='utf-8', errors='replace').read()
    if G not in raw:
        continue
    print('=====', sc, 'count=', raw.count(G))
    for m in re.finditer(G, raw):
        a = max(0, m.start() - 260)
        ctx = raw[a:m.end() + 90]
        # find enclosing object header
        hdr = None
        for h in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n', raw[:m.start()]):
            hdr = (h.group(1), h.group(2))
        print('  --- in !u!%s &%s' % hdr if hdr else '  --- ?')
        print('   ...' + ctx.replace('\n', ' | ')[-330:])
