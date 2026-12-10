# -*- coding: utf-8 -*-
"""Render a prefab module from its own YAML (positions, sprites, texts)."""
import io
import os
import re

from PIL import Image, ImageDraw, ImageFont

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
OUT = r'tools\uivision\out\stats_render.png'
MODULE_RT = 7367648203282682310
W, H = 410, 460

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    segs[int(m.group(2))] = (int(m.group(1)), txt[m.end():end])

GUID2PATH = {}
for root, dd, fs in os.walk('Assets'):
    for f in fs:
        if f.endswith('.png.meta'):
            p = os.path.join(root, f[:-5])
            try:
                g = re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1)
                GUID2PATH[g] = p
            except Exception:
                pass


def field(b, n):
    m = re.search(r'\n  ' + n + r': ([^\n]*)', b)
    return m.group(1).strip() if m else None


def gid(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else 0


def dec(s):
    if s is None:
        return ''
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return s.encode().decode('unicode_escape') if '\\u' in s else s


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')]


def vec2(s):
    return vec(s)[:2]


go_name, go_comp, go_act = {}, {}, {}
rt_owner, rt_ap, rt_size, rt_children = {}, {}, {}, {}
images, texts = {}, {}

for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_act[sid] = field(b, 'm_IsActive') == '1'
        go_comp[sid] = [int(c) for c in re.findall(r'- component: \{fileID: (\d+)\}', b)]
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_ap[sid] = vec2(field(b, 'm_AnchoredPosition'))
        rt_size[sid] = vec2(field(b, 'm_SizeDelta'))
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', b)]
    elif cls == 114:
        g = gid(field(b, 'm_GameObject'))
        if 'm_Sprite:' in b:
            sp = field(b, 'm_Sprite') or ''
            gm = re.search(r'guid: (\w+)', sp)
            images[g] = {'guid': gm.group(1) if gm else None,
                         'color': vec(field(b, 'm_Color'))}
        elif 'm_Text:' in b:
            fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
            fdb = fd.group(1) if fd else ''
            texts[g] = {'text': dec(field(b, 'm_Text')),
                        'size': int((re.search(r'm_FontSize: (\d+)', fdb) or [0, 16])[1]),
                        'align': int((re.search(r'm_Alignment: (\d+)', fdb) or [0, 4])[1])}

FONT = r'C:\Windows\Fonts\msyh.ttc'
cache = {}

W = int(round(rt_size[MODULE_RT][0]))
H = int(round(rt_size[MODULE_RT][1]))


def font(sz):
    if sz not in cache:
        cache[sz] = ImageFont.truetype(FONT, sz)
    return cache[sz]


canvas = Image.new('RGBA', (W, H), (7, 16, 40, 255))
draw = ImageDraw.Draw(canvas)


def walk(rt, ox, oy):
    for child in rt_children.get(rt, []):
        go = rt_owner.get(child)
        if not go_act.get(go, True):
            continue
        ax, ay = rt_ap[child]
        w, h = rt_size[child]
        cx, cy = ox + ax, oy + ay
        if go in images:
            path = GUID2PATH.get(images[go]['guid'])
            col = images[go]['color']
            alpha = col[3] if len(col) > 3 else 1.0
            if path and alpha > 0.01:
                im = Image.open(path).convert('RGBA')
                im = im.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS)
                if alpha < 0.99:
                    a = im.getchannel('A').point(lambda v: int(v * alpha))
                    im.putalpha(a)
                canvas.alpha_composite(im, (int(round(W / 2 + cx - w / 2)),
                                            int(round(H / 2 - cy - h / 2))))
        if go in texts:
            t = texts[go]
            if t['text'].strip():
                f = font(t['size'])
                al = t['align']
                anchor = 'lm' if al == 3 else ('rm' if al == 5 else 'mm')
                if al == 3:
                    px = W / 2 + cx - w / 2
                elif al == 5:
                    px = W / 2 + cx + w / 2
                else:
                    px = W / 2 + cx
                draw.text((px, H / 2 - cy), t['text'], font=f, fill=(255, 255, 255, 255), anchor=anchor)
        walk(child, cx, cy)


walk(MODULE_RT, 0, 0)
canvas.convert('RGB').save(OUT)
print('saved', OUT, canvas.size)
