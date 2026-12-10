# -*- coding: utf-8 -*-
import io
p = r'tools\uivision\_import_sub.py'
t = io.open(p, encoding='utf-8').read()
t = t.replace('src_root = roots[0]\n', 'src_root = roots[0]\nsrc_go_name = src_go.get(src_tr[src_root]["go"], "")\n', 1)
t = t.replace('dst_go.get(dst_tr[c]["go"], "") == src_name]', 'dst_go.get(dst_tr[c]["go"], "") == src_go_name]')
t = t.replace('dst_go.get(dst_tr[t]["go"], "") == src_name][0]', 'dst_go.get(dst_tr[t]["go"], "") == src_go_name][0]')
io.open(p, 'w', encoding='utf-8', newline='').write(t)
for i, l in enumerate(t.splitlines(), 1):
    if 'src_go_name' in l or '== src_name' in l:
        print(i, l.strip())
