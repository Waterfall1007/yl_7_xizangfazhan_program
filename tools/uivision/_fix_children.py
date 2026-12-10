# -*- coding: utf-8 -*-
import io, re
p = r'tools\uivision\_import_sub.py'
t = io.open(p, encoding='utf-8').read()
old = 'new_list = "\\n  - {fileID: %s}" % "\\n  - {fileID: ".join(ch_ids) if ch_ids else " []"'
new = 'new_list = "".join("\\n  - {fileID: %s}" % x for x in ch_ids) if ch_ids else " []"'
if old in t:
    t = t.replace(old, new)
    io.open(p, 'w', encoding='utf-8', newline='').write(t)
    print('tool patched')
else:
    print('PATTERN NOT FOUND — inspect manually')
# repair the target prefab: any "  - {fileID: N" without closing brace
pf = r'Assets\UIPerfabs\环境panel.prefab'
s = io.open(pf, encoding='utf-8').read()
s2, n = re.subn(r'^  - \{fileID: (\d+)\n', '  - {fileID: \\1}\n', s, flags=re.M)
print('repaired child entries:', n)
io.open(pf, 'w', encoding='utf-8', newline='').write(s2)
