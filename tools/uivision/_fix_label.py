# -*- coding: utf-8 -*-
"""Revert the wrongly moved white title text and move the real tab label left."""
import re, io, shutil, datetime

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
TAB_LABEL_GO = 1712089996026164558     # 设备列表 tab label (sd -97/-17)
WRONG_GO = 8331562972013716751         # white 220x24 title, wrongly moved to -25.55
WRONG_RESTORE = -5.55
TAB_LABEL_DX = -20.0

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = []
for k, m in enumerate(ms):
    segs.append((m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]))


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


out = txt
for target_go, label in ((TAB_LABEL_GO, '设备列表 tab label'), (WRONG_GO, 'white title')):
    hit = None
    for hdr, body in segs:
        if not hdr.startswith('--- !u!224 &'):
            continue
        if gid_of(field(body, 'm_GameObject')) == target_go:
            hit = (hdr, body)
            break
    assert hit, label
    hdr, body = hit
    m = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', body)
    oldx, y = float(m.group(1)), m.group(2)
    if target_go == WRONG_GO:
        newx = WRONG_RESTORE
    else:
        newx = oldx + TAB_LABEL_DX
    body2 = body.replace(m.group(0), 'm_AnchoredPosition: {x: %g, y: %s}' % (newx, y), 1)
    assert (hdr + body) in out
    out = out.replace(hdr + body, hdr + body2, 1)
    print('%-22s ap.x: %g -> %g' % (label, oldx, newx))

bak = r'_backups\uivision\环境panel.prefab.before_label_' + datetime.datetime.now().strftime('%H%M')
shutil.copyfile(PREFAB, bak)
io.open(PREFAB, 'w', encoding='utf-8', newline='').write(out)
print('written; backup =', bak)
