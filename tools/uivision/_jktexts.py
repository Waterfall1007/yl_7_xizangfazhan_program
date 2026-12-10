# -*- coding: utf-8 -*-
"""List every active Text (Legacy) in the two 检卡 modules with its rect, font size, colour."""
import re
import sys

sys.path.insert(0, r'tools\uivision')
import apply_rect as A

PREFAB = r'Assets\UIPerfabs\人员panel.prefab'
docs, gos, trs, rows, root = A.layout(PREFAB, 3096, 1204)

MODS = [('3451523995723132793', '检卡实时监测'), ('3428605403639540078', '检卡记录')]


def texts(fid):
    go = trs[fid]['go']
    out = []
    for _did, (cls, body) in docs.items():
        if cls != '114' or not re.search(r'm_GameObject: \{fileID: %s\}' % go, body):
            continue
        t = re.search(r'm_Text: (.*)', body)
        if not t:
            continue
        val = t.group(1).strip()
        if val.startswith('"'):
            val = val.strip('"')
            try:
                val = val.encode().decode('unicode_escape')
            except Exception:
                pass
        fs = re.search(r'm_FontSize: (\d+)', body)
        col = re.search(r'm_Color: \{r: ([-\d.e]+), g: ([-\d.e]+), b: ([-\d.e]+)', body)
        out.append((val, int(fs.group(1)) if fs else 0,
                    tuple(round(float(v), 3) for v in col.groups()) if col else None))
    return out


for mod, label in MODS:
    print('==', label)
    seen = set()

    def walk(fid, vis):
        if fid in seen or fid not in trs:
            return
        seen.add(fid)
        vis = vis and gos.get(trs[fid]['go'], {}).get('active', True)
        for val, fs, col in texts(fid):
            if vis:
                x, y, w, h = rows[fid]['rect'] if fid in rows else (0, 0, 0, 0)
                print('   x=%.1f top=%.1f w=%.1f h=%.1f fs=%d col=%s %r' % (
                    x, 1204 - (y + h), w, h, fs, col, val))
        for c in trs[fid]['children']:
            walk(c, vis)

    walk(mod, True)
