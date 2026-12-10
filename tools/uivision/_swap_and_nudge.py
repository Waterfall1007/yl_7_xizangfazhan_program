# -*- coding: utf-8 -*-
"""Swap the two tab-bar sprites and nudge the 设备列表 label left."""
import re, io, codecs, glob, os, shutil, datetime

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
LABEL_DX = -20.0  # design px to move 设备列表 label left

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()

# --- guid lookup for the two bar sprites ---
def guid_of(png):
    meta = png + '.meta'
    t = io.open(meta, encoding='utf-8', errors='replace').read(400)
    return re.search(r'guid: ([0-9a-f]{32})', t).group(1)

g_jx = guid_of(r'Assets\UI\安全集成平台_slices\视频监控-井巷工程.png')
g_sb = guid_of(r'Assets\UI\安全集成平台_slices\视频监控-设备列表.png')
print('井巷工程.png guid =', g_jx)
print('设备列表.png guid =', g_sb)

# --- locate the two Image components by their owning GameObject name ---
def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm

def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None

segs = []
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
for k, m in enumerate(ms):
    start = m.start()
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs.append((txt[start:m.end()], txt[m.end():end]))

def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def hid(hdr):
    return int(re.search(r'&(\d+)', hdr).group(1))


go_name = {}
for hdr, body in segs:
    if hdr.startswith('--- !u!1 &'):
        go_name[hid(hdr)] = dec(field(body, 'm_Name'))

targets = {}
for hdr, body in segs:
    if 'm_Sprite:' not in body:
        continue
    g = gid_of(field(body, 'm_GameObject'))
    nm = go_name.get(g)
    if nm in ('tab条_井巷', 'tab条_设备'):
        targets[nm] = (hdr, body)

print('found:', list(targets))
assert len(targets) == 2, targets

new_txt = txt
for nm, want_guid in (('tab条_井巷', g_sb), ('tab条_设备', g_jx)):
    hdr, body = targets[nm]
    old = body
    body2, n = re.subn(r'm_Sprite: \{fileID: -?\d+, guid: [0-9a-f]{32}, type: \d+\}',
                       'm_Sprite: {fileID: 21300000, guid: %s, type: 3}' % want_guid, body, count=1)
    assert n == 1, (nm, n)
    new_txt = new_txt.replace(hdr + old, hdr + body2, 1)
    print('%s -> guid %s' % (nm, want_guid))

# --- move 设备列表 label left ---
m = re.search(r'--- !u!114 &(\d+)\n(.*?)(?=\n--- )', new_txt, flags=re.S)
# find label RT: GameObject named '设备列表' under Changebuttons whose child Text (Legacy) has text 设备列表
# simpler: find the RectTransform whose parent chain is Changebuttons (1)/设备列表 and is the label's
# -> the label RT is the parent of the Text (Legacy) that holds the string
lbl_go = None
for hdr, body in segs:
    if '"m_Text"' in body or 'm_Text:' in body:
        pass
for hdr, body in segs:
    if 'm_Text:' not in body:
        continue
    t = field(body, 'm_Text')
    t = dec(t) if t else ''
    if t == '设备列表':
        g = gid_of(field(body, 'm_GameObject'))
        if go_name.get(g) == 'Text (Legacy)':
            lbl_go = g
            print('label Text GO =', g)

assert lbl_go, 'label not found'

# its parent RectTransform
parent = None
for hdr, body in segs:
    if hdr.startswith('--- !u!224 &'):
        if gid_of(field(body, 'm_GameObject')) == lbl_go:
            parent = hdr
print('label RT header =', parent.strip())

if parent:
    # patch the m_AnchoredPosition x inside that block
    idx = new_txt.index(parent)
    end = new_txt.index('\n--- ', idx)
    blk = new_txt[idx:end]
    mm = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', blk)
    oldx, y = float(mm.group(1)), mm.group(2)
    newx = oldx + LABEL_DX
    blk2 = blk.replace(mm.group(0), 'm_AnchoredPosition: {x: %g, y: %s}' % (newx, y))
    new_txt = new_txt[:idx] + blk2 + new_txt[end:]
    print('label ap.x: %g -> %g' % (oldx, newx))

bak = r'_backups\uivision\环境panel.prefab.before_swap_' + datetime.datetime.now().strftime('%H%M')
shutil.copyfile(PREFAB, bak)
io.open(PREFAB, 'w', encoding='utf-8', newline='').write(new_txt)
print('written; backup =', bak)
