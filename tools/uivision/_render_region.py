# -*- coding: utf-8 -*-
"""Render a region of the prefab (local space of a given node) to inspect overlaps."""
import io
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
FONT = r'C:\Windows\Fonts\msyh.ttc'

t = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', t))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(t)
    segs[int(m.group(2))] = (int(m.group(1)), t[m.end():end])


def f(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if s is None:
        return ''
    if len(s) > 1 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape')


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')]


name = {i: dec(f(b, 'm_Name')) for i, (cls, b) in segs.items() if cls == 1}
owner, ap, size, kids, act = {}, {}, {}, {}, {}
for i, (cls, b) in segs.items():
    if cls == 224:
        owner[i] = gid(f(b, 'm_GameObject'))
        ap[i] = vec(f(b, 'm_AnchoredPosition'))[:2]
        size[i] = vec(f(b, 'm_SizeDelta'))[:2]
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        kids[i] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]
for i, (cls, b) in segs.items():
    if cls == 1:
        act[i] = f(b, 'm_IsActive') == '1'

GUID2PATH = {}
for root, dd, fs in os.walk('Assets'):
    for x in fs:
        if x.endswith('.png.meta'):
            p = os.path.join(root, x[:-5])
            try:
                GUID2PATH[re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)] = p
            except Exception:
                pass

images, texts = {}, {}
for i, (cls, b) in segs.items():
    if cls != 114:
        continue
    g = gid(f(b, 'm_GameObject'))
    if 'fe87c0e1cc204ed48ad3b37840f39efc' in (f(b, 'm_Script') or ''):
        gm = re.search(r'guid: (\w+)', f(b, 'm_Sprite') or '')
        images[g] = {'guid': gm.group(1) if gm else None, 'color': vec(f(b, 'm_Color'))}
    elif 'm_FontData' in b and f(b, 'm_Enabled') != '0':
        fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
        fdb = fd.group(1) if fd else ''
        texts[g] = {'text': dec(f(b, 'm_Text')),
                    'size': int((re.search(r'm_FontSize: (\d+)', fdb) or [0, 16])[1]),
                    'align': int((re.search(r'm_Alignment: (\d+)', fdb) or [0, 4])[1])}

ROOT_NAME = sys.argv[1] if len(sys.argv) > 1 else 'Right'
X0, Y0, W, H = -100.0, -620.0, 1620.0, 1240.0
OUT = r'tools\uivision\out\region_%s.png' % ROOT_NAME

root_rt = [r for r, o in owner.items() if name.get(o) == ROOT_NAME][0]
print('root', ROOT_NAME, 'rt', root_rt, 'ap', ap[root_rt], 'size', size[root_rt])

cache = {}


def font(sz):
    if sz not in cache:
        cache[sz] = ImageFont.truetype(FONT, max(8, int(sz)))
    return cache[sz]


canvas = Image.new('RGBA', (int(W), int(H)), (7, 16, 40, 255))
draw = ImageDraw.Draw(canvas)


def px(cx):
    return cx - X0


def py(cy):
    return H - (cy - Y0)


def walk(node, ox, oy):
    for child in kids.get(node, []):
        go = owner.get(child)
        if not act.get(go, True):
            continue
        cx, cy = ox + ap[child][0], oy + ap[child][1]
        w, h = size[child]
        if go in images and images[go]['guid']:
            path = GUID2PATH.get(images[go]['guid'])
            col = images[go]['color']
            alpha = col[3] if len(col) > 3 else 1.0
            if path and alpha > 0.01:
                im = Image.open(path).convert('RGBA')
                im = im.resize((max(1, int(round(abs(w)))), max(1, int(round(abs(h))))), Image.LANCZOS)
                r, g, b = [int(round(c * 255)) for c in col[:3]]
                if (r, g, b) != (255, 255, 255):
                    solid = Image.new('RGBA', im.size, (r, g, b, 255))
                    solid.putalpha(im.getchannel('A'))
                    im = solid
                if alpha < 0.99:
                    im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
                canvas.alpha_composite(im, (int(px(cx - w / 2)), int(py(cy + h / 2))))
        if go in texts:
            tt = texts[go]
            if tt['text'].strip():
                al = tt['align']
                anchor = 'lm' if al == 3 else ('rm' if al == 5 else 'mm')
                x = px(cx - w / 2) if al == 3 else (px(cx + w / 2) if al == 5 else px(cx))
                draw.text((x, py(cy)), tt['text'], font=font(tt['size']), fill=(255, 255, 255, 255), anchor=anchor)
        walk(child, cx, cy)


walk(root_rt, 0, 0)

# outline the buttons of interest
for rt, go in owner.items():
    nm = name.get(go, '')
    if nm in ('看板', '收起', '消警btn', '复位btn', '指南针 (1)') and '--clean' not in sys.argv:
        cx, cy = ap[rt]
        w, h = size[rt]
        draw.rectangle([px(cx - w / 2), py(cy + h / 2), px(cx + w / 2), py(cy - h / 2)],
                       outline=(255, 90, 90, 255), width=2)
        draw.text((px(cx - w / 2) + 3, py(cy + h / 2) + 2), nm, font=font(14), fill=(255, 140, 140, 255))

# right frame extent (bg (1) of Right)
for rt, go in owner.items():
    if name.get(go) == 'bg (1)':
        cx, cy = ap[rt]
        w, h = size[rt]
        draw.rectangle([px(cx - w / 2), py(cy + h / 2), px(cx + w / 2), py(cy - h / 2)],
                       outline=(90, 255, 140, 255), width=2)

canvas.convert('RGB').save(OUT)
print('saved', OUT)


