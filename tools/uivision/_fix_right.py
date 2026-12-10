# -*- coding: utf-8 -*-
"""Right column modules: titles, pie+legend side by side, table header bg, grid colors."""
import io
import os
import re
import shutil

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()

parts = re.split(r'(?m)^(--- !u!\d+ &-?\d+\n)', raw)
pre = parts[0]
heads = parts[1::2]
bodies = parts[2::2]
ids = [int(re.search(r'&(-?\d+)', h).group(1)) for h in heads]
assert len(ids) == len(set(ids)), 'duplicate ids'
body = dict(zip(ids, bodies))
n0 = len(ids)


def rep(i, old, new, cnt=1):
    b = body[i]
    c = b.count(old)
    assert c == cnt, 'seg %d: expected %d got %d for %r' % (i, cnt, c, old[:60])
    body[i] = b.replace(old, new)


def esc(s):
    return ''.join('\\u%04X' % ord(ch) for ch in s)


def go_of(rt):
    return int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', body[rt]).group(1))


def text_comp(rt):
    go = go_of(rt)
    for c in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', body[go])]:
        if 'm_FontData' in body[c]:
            return c
    raise AssertionError('no text comp on rt %d' % rt)


OLD_TITLE = '"%s"' % esc('监控设备状态统计')

# ---------- 1. titles ----------
TITLES = {
    1247260491506923985: '报警类型统计',
    1247260492137054211: '井下环境报警监测',
    3403028504062368698: '历史报警次数统计',
}
for rt, name in TITLES.items():
    c = text_comp(rt)
    rep(c, 'm_Text: ' + OLD_TITLE, 'm_Text: "%s"' % esc(name))

# ---------- 2. module 1: pie + legend side by side ----------
RING_GO = 1247260491505665641
RING_RT = 1247260491505665652
RING_C = 1247260491505665654
rep(RING_GO, 'm_IsActive: 0', 'm_IsActive: 1')
rep(RING_RT, '  m_AnchoredPosition: {x: -3.1000977, y: -146.54999}', '  m_AnchoredPosition: {x: 0, y: -168}')
rep(RING_RT, '  m_SizeDelta: {x: 150, y: 150}', '  m_SizeDelta: {x: 386, y: 275}')
# series center / radius
rep(RING_C, '      m_Center:\n      - 0.5\n      - 0.45', '      m_Center:\n      - 0.357\n      - 0.5')
rep(RING_C, '      m_Radius:\n      - 0.3\n      - 0.35', '      m_Radius:\n      - 0.2\n      - 0.27')
# legend: move to the right, vertical, larger items
s = body[RING_C].index('  m_Legends:\n')
e = body[RING_C].index('  m_Tooltips:\n')
leg = body[RING_C][s:e]
leg2 = leg.replace(
    '      m_Align: 5\n      m_Left: 0\n      m_Right: 0\n      m_Top: 0\n      m_Bottom: -70\n',
    '      m_Align: 8\n      m_Left: 0\n      m_Right: 10\n      m_Top: 0\n      m_Bottom: 0\n')
assert leg2 != leg, 'legend location not replaced'
leg3 = leg2.replace('    m_ItemWidth: 12\n    m_ItemHeight: 12\n    m_ItemGap: 10\n',
                    '    m_ItemWidth: 14\n    m_ItemHeight: 14\n    m_ItemGap: 18\n')
assert leg3 != leg2, 'legend item size not replaced'
leg4 = leg3.replace(
    '      m_Color: {r: 0.16220188, g: 0.60599166, b: 0.764151, a: 1}\n'
    '      m_BackgroundColor: {r: 0, g: 0, b: 0, a: 0}\n'
    '      m_FontSize: 17\n',
    '      m_Color: {r: 0.85, g: 0.9, b: 1, a: 1}\n'
    '      m_BackgroundColor: {r: 0, g: 0, b: 0, a: 0}\n'
    '      m_FontSize: 16\n')
assert leg4 != leg3, 'legend text style not replaced'
assert leg4.count('      m_Alignment: 4\n') == 1
leg5 = leg4.replace('      m_Alignment: 4\n', '      m_Alignment: 3\n')
body[RING_C] = body[RING_C][:s] + leg5 + body[RING_C][e:]

# decorative ring + backdrop behind the pie
for rt_go, rt, old in (
        (1247260492280182376, 1247260492280182377, '  m_AnchoredPosition: {x: -3.1, y: -157.8}'),
        (1247260492251749322, 1247260492251749323, '  m_AnchoredPosition: {x: -3.1000977, y: -157.79999}')):
    rep(rt_go, 'm_IsActive: 0', 'm_IsActive: 1')
    rep(rt, old, '  m_AnchoredPosition: {x: -55.2, y: -168}')

# ---------- 3. module 2: header row + list ----------
HDR_GO = 4565532087503452665
HDR_RT = 5130761285452583420
LIST_GO = 8103015995913156603
LIST_RT = 2223224109449123471
rep(HDR_GO, 'm_IsActive: 0', 'm_IsActive: 1')
rep(HDR_RT, '  m_AnchoredPosition: {x: -246.0303, y: 154.47037}', '  m_AnchoredPosition: {x: 0, y: 113}')
rep(LIST_GO, 'm_IsActive: 0', 'm_IsActive: 1')
rep(LIST_RT, '  m_AnchoredPosition: {x: -246.32309, y: 42.128906}', '  m_AnchoredPosition: {x: 0, y: -27.5}')
rep(LIST_RT, '  m_SizeDelta: {x: 381.3884, y: 202.3406}', '  m_SizeDelta: {x: 381.3884, y: 231}')

# header labels a touch bigger, and laid out on an even 5-column grid
for rt in (7064821485259116985, 198924805791772747, 5089873694896576840,
           3121704963036346964, 118885569203594114):
    rep(text_comp(rt), '    m_FontSize: 15\n', '    m_FontSize: 16\n')

HEADER_COLS = [(7064821485259116985, -150), (198924805791772747, -75),
               (5089873694896576840, 0), (3121704963036346964, 75),
               (118885569203594114, 150)]
for rt, x in HEADER_COLS:
    body[rt] = re.sub(r'  m_AnchoredPosition: \{x: [-\d.e]+, y: ([-\d.e]+)\}',
                      lambda m: '  m_AnchoredPosition: {x: %g, y: %s}' % (x, m.group(1)),
                      body[rt], count=1)
    body[rt] = re.sub(r'  m_SizeDelta: \{x: [-\d.e]+, y: ([-\d.e]+)\}',
                      lambda m: '  m_SizeDelta: {x: 74, y: %s}' % m.group(1),
                      body[rt], count=1)

# add CanvasRenderer + Image (background) to the header row
CR_ID = 8600000000000000001
IMG_ID = 8600000000000000002
assert CR_ID not in body and IMG_ID not in body
GO_BLOCK = body[HDR_GO]
assert 'm_Component:\n  - component: {fileID: %d}\n' % HDR_RT in GO_BLOCK
body[HDR_GO] = GO_BLOCK.replace(
    'm_Component:\n  - component: {fileID: %d}\n' % HDR_RT,
    'm_Component:\n  - component: {fileID: %d}\n  - component: {fileID: %d}\n  - component: {fileID: %d}\n'
    % (HDR_RT, CR_ID, IMG_ID))

body[CR_ID] = (
    'CanvasRenderer:\n'
    '  m_ObjectHideFlags: 0\n'
    '  m_CorrespondingSourceObject: {fileID: 0}\n'
    '  m_PrefabInstance: {fileID: 0}\n'
    '  m_PrefabAsset: {fileID: 0}\n'
    '  m_GameObject: {fileID: %d}\n'
    '  m_CullTransparentMesh: 1\n' % HDR_GO)

body[IMG_ID] = (
    'MonoBehaviour:\n'
    '  m_ObjectHideFlags: 0\n'
    '  m_CorrespondingSourceObject: {fileID: 0}\n'
    '  m_PrefabInstance: {fileID: 0}\n'
    '  m_PrefabAsset: {fileID: 0}\n'
    '  m_GameObject: {fileID: %d}\n'
    '  m_Enabled: 1\n'
    '  m_EditorHideFlags: 0\n'
    '  m_Script: {fileID: 11500000, guid: fe87c0e1cc204ed48ad3b37840f39efc, type: 3}\n'
    '  m_Name: \n'
    '  m_EditorClassIdentifier: \n'
    '  m_Material: {fileID: 0}\n'
    '  m_Color: {r: 0.09019608, g: 0.15686275, b: 0.29803923, a: 1}\n'
    '  m_RaycastTarget: 0\n'
    '  m_RaycastPadding: {x: 0, y: 0, z: 0, w: 0}\n'
    '  m_Maskable: 1\n'
    '  m_OnCullStateChanged:\n'
    '    m_PersistentCalls:\n'
    '      m_Calls: []\n'
    '  m_Sprite: {fileID: 0}\n'
    '  m_Type: 0\n'
    '  m_PreserveAspect: 0\n'
    '  m_FillCenter: 1\n'
    '  m_FillMethod: 4\n'
    '  m_FillAmount: 1\n'
    '  m_FillClockwise: 1\n'
    '  m_FillOrigin: 0\n'
    '  m_UseSpriteMesh: 0\n'
    '  m_PixelsPerUnitMultiplier: 1\n' % HDR_GO)

# ---------- 4. module 3: chart placement + grid colors ----------
CH_GO = 9165228032818489483
CH_RT = 5725936292035090549
CH_C = 4472692129991672076
rep(CH_GO, 'm_IsActive: 0', 'm_IsActive: 1')
rep(CH_RT, '  m_AnchoredPosition: {x: -262.76, y: 79.44998}', '  m_AnchoredPosition: {x: 0, y: -20}')
rep(CH_RT, '  m_SizeDelta: {x: 408.12, y: 258.9}', '  m_SizeDelta: {x: 400, y: 250}')

GRID = 0 | (78 << 8) | (168 << 16) | (255 << 24)   # #004EA8
SPLIT_OLD = ('    m_SplitLine:\n'
             '      m_Show: 1\n'
             '      m_LineStyle:\n'
             '        m_Show: 1\n'
             '        m_Type: 5\n'
             '        m_Color:\n'
             '          serializedVersion: 2\n'
             '          rgba: 0\n')
SPLIT_NEW = SPLIT_OLD.replace('rgba: 0', 'rgba: %d' % GRID)
cb = body[CH_C]
occ = [m.start() for m in re.finditer(re.escape(SPLIT_OLD), cb)]
assert len(occ) == 3, 'expected 3 visible split lines, got %d' % len(occ)
# replace the 1st (x axis) and 3rd (y axis); keep 2nd (hidden secondary x axis) as is
new_cb = (cb[:occ[0]] + SPLIT_NEW + cb[occ[0] + len(SPLIT_OLD):occ[1]]
          + SPLIT_NEW + cb[occ[1] + len(SPLIT_OLD):occ[2]]
          + cb[occ[2]:])
body[CH_C] = new_cb

# ---------- write ----------
out = pre + ''.join(h + body[i] for h, i in zip(heads, ids))
for nid in (CR_ID, IMG_ID):
    out += '--- !u!%d &%d\n' % (222 if nid == CR_ID else 114, nid) + body[nid]
assert out.count('--- !u!') == n0 + 2

bak = r'_backups\uivision\环境panel.prefab.before_right_modules'
if not os.path.exists(bak):
    shutil.copy2(P, bak)
io.open(P, 'w', encoding='utf-8', newline='').write(out)
print('segments %d -> %d (added 2)' % (n0, n0 + 2))
print('wrote', P, 'backup', bak)
