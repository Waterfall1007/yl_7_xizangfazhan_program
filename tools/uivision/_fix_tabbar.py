# -*- coding: utf-8 -*-
"""Rebuild env panel tab bar so the highlight comes from Changebuttons' two half
images (not from per-module 408px bars), and center both labels.

Steps:
 1. crop 4 half sprites (217x47) from the two 408x47 sources
 2. write .png + .meta (fresh guids) under Assets/UI/安全集成平台_slices/
 3. patch 环境panel.prefab:
      - 井巷工程 button Image -> 左亮, alpha 1
      - 设备列表 button Image -> 右暗, alpha 1
      - ButtonManager_New onSelect/onDeselect -> matching halves
      - tab条_井巷 / tab条_设备 -> m_IsActive: 0
      - both label Texts -> centered 120x30 at (0,-2)
"""
import re, os, shutil, uuid, codecs
from PIL import Image

ROOT = r'C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program'
SLICES = os.path.join(ROOT, r'Assets\UI\安全集成平台_slices')
PREFAB = os.path.join(ROOT, r'Assets\UIPerfabs\环境panel.prefab')
SRC_JX = os.path.join(SLICES, '视频监控-井巷工程.png')   # bright left
SRC_SB = os.path.join(SLICES, '视频监控-设备列表.png')   # bright right

im_jx = Image.open(SRC_JX).convert('RGBA')
im_sb = Image.open(SRC_SB).convert('RGBA')
print('sources', im_jx.size, im_sb.size)

W, H = 205, 47   # right crop starts at 408-205=203, matching the 203.3px button offset
halves = {
    '左亮': im_jx.crop((0, 0, W, H)),
    '右暗': im_jx.crop((im_jx.size[0] - W, 0, im_jx.size[0], H)),
    '左暗': im_sb.crop((0, 0, W, H)),
    '右亮': im_sb.crop((im_sb.size[0] - W, 0, im_sb.size[0], H)),
}

META_TMPL = open(os.path.join(SLICES, '视频监控-设备列表.png.meta'), encoding='utf-8').read()

guids = {}
for state, img in halves.items():
    fn = '环境tab_%s.png' % state
    path = os.path.join(SLICES, fn)
    img.save(path)
    g = uuid.uuid4().hex
    guids[state] = g
    meta = re.sub(r'guid: [0-9a-f]{32}', 'guid: ' + g, META_TMPL, count=1)
    open(path + '.meta', 'w', encoding='utf-8', newline='\n').write(meta)
    print('wrote', fn, img.size, g)

RAW = open(PREFAB, encoding='utf-8', errors='replace').read()
orig = RAW
backup = PREFAB + '.bak_tabbar_' + 'run'
shutil.copy2(PREFAB, backup)


def sub_once(pattern, repl, text, tag):
    new, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        print('!! %s matched %d' % (tag, n))
    return new


# ---- 1. button Images: sprite + alpha 1 -------------------------------------
img_jx = '8198127827554025175'   # 井巷工程 Image
img_sb = '7676396415519866329'   # 设备列表 Image
for cid, state in ((img_jx, '左亮'), (img_sb, '右暗')):
    pat = r'(--- !u!114 &%s\n(?:.*?\n)*?  m_Sprite: )\{fileID: 0\}' % cid
    RAW = sub_once(pat, r'\g<1>{fileID: 21300000, guid: %s, type: 3}' % guids[state], RAW,
                   'sprite ' + cid)
    pat = r'(--- !u!114 &%s\n(?:.*?\n)*?  m_Color: \{r: 1, g: 1, b: 1, a: )0\.000000\}' % cid
    RAW = sub_once(pat, r'\g<1>1}', RAW, 'alpha ' + cid)

# ---- 2. ButtonManager_New sprites ------------------------------------------
bm_jx = '1285184101043019996'
bm_sb = '8415583573495282738'
for cid, on, off in ((bm_jx, '左亮', '左暗'), (bm_sb, '右亮', '右暗')):
    pat = r'(--- !u!114 &%s\n(?:.*?\n)*?  onSelectUI: \{fileID: 21300000, guid: )[0-9a-f]+' % cid
    RAW = sub_once(pat, r'\g<1>' + guids[on], RAW, 'onSelect ' + cid)
    pat = r'(--- !u!114 &%s\n(?:.*?\n)*?  onDeselectUI: \{fileID: 21300000, guid: )[0-9a-f]+' % cid
    RAW = sub_once(pat, r'\g<1>' + guids[off], RAW, 'onDeselect ' + cid)

# ---- 3. per-module 408 bars off -------------------------------------------
for gid in ('4833709806899159435', '6744969455031905794'):   # tab条_井巷 / tab条_设备
    pat = r'(--- !u!1 &%s\n(?:.*?\n)*?  m_IsActive: )1' % gid
    RAW = sub_once(pat, r'\g<1>0', RAW, 'act ' + gid)

# ---- 4. labels: center inside each button ----------------------------------
# Text GOs are children of the buttons; set rect to 120x30 anchored center.
allb = re.findall(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', RAW, re.S)
byid = {bid: (cls, body) for cls, bid, body in allb}
tr2go = {}
for cls, bid, body in allb:
    if cls in ('4', '224'):
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
        if g:
            tr2go[bid] = g.group(1)


def name_of(gid):
    b = byid.get(gid)
    if not b:
        return '?'
    m = re.search(r'm_Name: (.*)', b[1])
    n = m.group(1).strip().strip('"')
    try:
        n = codecs.decode(n, 'unicode_escape')
    except Exception:
        pass
    return n


for btn in ('8474127706690539981', '7988863169169937682'):      # 井巷工程 / 设备列表
    btr = re.search(r'component: \{fileID: (\d+)\}', byid[btn][1]).group(1)
    for cls, bid, body in allb:
        if cls in ('4', '224'):
            f = re.search(r'm_Father: \{fileID: (\d+)\}', body)
            if f and f.group(1) == btr:
                go = tr2go[bid]
                if name_of(go).startswith('Text'):
                    seg_pat = r'(--- !u!224 &%s\n(?:.*?\n)*?)(  m_AnchorMin: \{[^}]*\}\n  m_AnchorMax: \{[^}]*\}\n  m_AnchoredPosition: \{[^}]*\}\n  m_SizeDelta: \{[^}]*\}\n  m_Pivot: \{[^}]*\}\n)' % bid
                    rep = (r'\g<1>'
                           '  m_AnchorMin: {x: 0.5, y: 0.5}\n'
                           '  m_AnchorMax: {x: 0.5, y: 0.5}\n'
                           '  m_AnchoredPosition: {x: 0, y: -2}\n'
                           '  m_SizeDelta: {x: 120, y: 30}\n'
                           '  m_Pivot: {x: 0.5, y: 0.5}\n')
                    RAW2, n = re.subn(seg_pat, rep, RAW, count=1)
                    print('label rect', name_of(go), 'go', go, 'matched', n)
                    RAW = RAW2

open(PREFAB, 'w', encoding='utf-8', newline='\n').write(RAW)
print('prefab patched; backup at', os.path.basename(backup), 'delta bytes', len(RAW) - len(orig))
print('guids', guids)
