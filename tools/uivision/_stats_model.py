# -*- coding: utf-8 -*-
"""Print the module subtree with RT ids, GO ids, anchors, act, sprite, text."""
import re, io, codecs, glob, os, sys

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
MODULE = sys.argv[1] if len(sys.argv) > 1 else '设备状态统计 (1)'

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [(m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]) for k, m in enumerate(ms)]


def hid(h):
    return int(re.search(r'&(\d+)', h).group(1))


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


go, act, rtb, img, tx, rtid, byrt = {}, {}, {}, {}, {}, {}, {}
for hdr, body in segs:
    cls = int(re.search(r'!u!(\d+)', hdr).group(1))
    i = hid(hdr)
    g = gid_of(field(body, 'm_GameObject'))
    if cls == 1:
        go[i] = dec(field(body, 'm_Name'))
        act[i] = field(body, 'm_IsActive')
    elif cls == 224:
        rtb[g] = body
        rtid[g] = i
        byrt[i] = g
    if g and 'm_Sprite:' in body:
        img[g] = body
    if g and 'm_Text:' in body:
        tx[g] = body

guidmap = {}
for meta in glob.glob('Assets/UI/**/*.png.meta', recursive=True):
    t = io.open(meta, encoding='utf-8', errors='replace').read(400)
    m = re.search(r'guid: ([0-9a-f]{32})', t)
    if m:
        guidmap[m.group(1)] = os.path.basename(meta)[:-5]


def kids_of_rt(rt_id):
    g = byrt.get(rt_id)
    if g is None or g not in rtb:
        return []
    m = re.search(r'm_Children:\n((?:  - \{fileID: -?\d+\}\n)+)', rtb[g])
    return [int(x) for x in re.findall(r'fileID: (-?\d+)', m.group(1))] if m else []


root_go = None
for g, n in go.items():
    if n == MODULE:
        root_go = g
        break
print('module GO', root_go, 'RT', rtid[root_go])


def walk(rt_id, depth):
    g = byrt.get(rt_id)
    if g is None:
        print('  ' * depth + 'RT %d -> no GO' % rt_id)
        return
    b = rtb.get(g, '')
    info = []
    if g in img:
        m = re.search(r'm_Sprite: \{fileID: -?\d+, guid: ([0-9a-f]{32})', img[g])
        info.append('sprite=' + (guidmap.get(m.group(1), '?') if m else 'none'))
        col = field(img[g], 'm_Color')
        if col:
            info.append('color=' + col)
    if g in tx:
        info.append('text="%s"' % (dec(field(tx[g], 'm_Text')) or ''))
        for f in ('m_FontSize', 'm_Alignment', 'm_Color', 'm_FontStyle'):
            v = field(tx[g], f)
            if v:
                info.append('%s=%s' % (f.replace('m_', ''), v))
    print('%s%s  rt=%d go=%d act=%s anchor=%s ap=%s size=%s %s' % (
        '  ' * depth, go[g], rt_id, g, act.get(g),
        field(b, 'm_AnchorMin'), field(b, 'm_AnchoredPosition'), field(b, 'm_SizeDelta'),
        ' '.join(info)))
    for k in kids_of_rt(rt_id):
        walk(k, depth + 1)


walk(rtid[root_go], 0)
