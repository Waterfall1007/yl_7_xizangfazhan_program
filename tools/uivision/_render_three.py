# -*- coding: utf-8 -*-
"""Render the three right-column modules from the prefab YAML and stack them at real spacing."""
import io
import os
import re

from PIL import Image, ImageDraw, ImageFont

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
OUT = r'tools\uivision\out\right_modules.png'
MODS = [
    ('报警类型统计', 1247260492479163340),
    ('井下环境报警监测', 1247260492768694011),
    ('历史报警次数统计', 7141359305152120105),
]
PAD = 40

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
    return s.encode('latin-1', 'backslashreplace').decode('unicode_escape') if '\\u' in s else s


def vec(s):
    return [float(x) for x in re.findall(r'-?[\d.]+', s or '0,0')]


go_name, go_act = {}, {}
rt_owner, rt_ap, rt_size, rt_children = {}, {}, {}, {}
images, texts = {}, {}

for sid, (cls, b) in segs.items():
    if cls == 1:
        go_name[sid] = dec(field(b, 'm_Name'))
        go_act[sid] = field(b, 'm_IsActive') == '1'
    elif cls == 224:
        rt_owner[sid] = gid(field(b, 'm_GameObject'))
        rt_ap[sid] = vec(field(b, 'm_AnchoredPosition'))[:2]
        rt_size[sid] = vec(field(b, 'm_SizeDelta'))[:2]
        seg = b.split('m_Children:')[1].split('m_Father')[0]
        rt_children[sid] = [int(c) for c in re.findall(r'- \{fileID: (\d+)\}', seg)]
    elif cls == 114:
        g = gid(field(b, 'm_GameObject'))
        script = field(b, 'm_Script') or ''
        if 'fe87c0e1cc204ed48ad3b37840f39efc' in script:
            sp = field(b, 'm_Sprite') or ''
            gm = re.search(r'guid: (\w+)', sp)
            images[g] = {'guid': gm.group(1) if gm else None,
                         'color': vec(field(b, 'm_Color'))}
        elif 'm_Text:' in b:
            fd = re.search(r'm_FontData:\n(.*?)(?=\n  m_[A-Z])', b, re.S)
            fdb = fd.group(1) if fd else ''
            if field(b, 'm_Enabled') == '0':
                continue
            texts[g] = {'text': dec(field(b, 'm_Text')),
                        'size': int((re.search(r'm_FontSize: (\d+)', fdb) or [0, 16])[1]),
                        'align': int((re.search(r'm_Alignment: (\d+)', fdb) or [0, 4])[1])}

PARENT = {}
for _p, _cs in rt_children.items():
    for _c in _cs:
        PARENT[_c] = _p

PIES = {}
PIE_LIST = []
for _sid, (_cls, _b) in segs.items():
    if 'm_Series:' not in _b:
        continue
    _ser = _b[_b.index('m_Series:'):]
    _mt = re.search(r'\n    m_Type: (\d+)', _ser)
    _mc = re.search(r'\n      m_Center:\n((?:      - [^\n]*\n)+)', _ser)
    _mr = re.search(r'\n      m_Radius:\n((?:      - [^\n]*\n)+)', _ser)
    if not (_mt and _mc and _mr) or _mt.group(1) != '2':
        continue
    _center = [float(x) for x in re.findall(r'-?\d+\.?\d*', _mc.group(1))]
    _radius = [float(x) for x in re.findall(r'-?\d+\.?\d*', _mr.group(1))]
    _node = _sid
    PIE_LIST.append((_sid, _center, _radius))

FONT = r'C:\Windows\Fonts\msyh.ttc'
cache = {}


def font(sz):
    if sz not in cache:
        cache[sz] = ImageFont.truetype(FONT, sz)
    return cache[sz]


def render(rt):
    W = int(round(rt_size[rt][0]))
    H = int(round(rt_size[rt][1]))
    canvas = Image.new('RGBA', (W, H + PAD * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    def walk(node, ox, oy):
        for child in rt_children.get(node, []):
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
                if alpha > 0.01 and path:
                    im = Image.open(path).convert('RGBA')
                    im = im.resize((max(1, int(round(w))), max(1, int(round(h)))), Image.LANCZOS)
                    r, g, b = [int(round(c * 255)) for c in col[:3]]
                    if (r, g, b) != (255, 255, 255):
                        solid = Image.new('RGBA', im.size, (r, g, b, 255))
                        solid.putalpha(im.getchannel('A'))
                        im = solid
                    if alpha < 0.99:
                        im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
                    canvas.alpha_composite(im, (int(round(W / 2 + cx - w / 2)),
                                                int(round(H / 2 + PAD - cy - h / 2))))
                elif alpha > 0.01 and images[go]['guid'] and images[go]['guid'].startswith('00000000'):
                    r, g, b = [int(round(c * 255)) for c in col[:3]]
                    box = Image.new('RGBA', (max(1, int(round(w))), max(1, int(round(h)))),
                                    (r, g, b, int(round(alpha * 255))))
                    canvas.alpha_composite(box, (int(round(W / 2 + cx - w / 2)),
                                                 int(round(H / 2 + PAD - cy - h / 2))))
            if go in texts:
                t = texts[go]
                if t['text'].strip():
                    f = font(t['size'])
                    al = t['align']
                    anchor = 'lm' if al == 3 else ('rm' if al == 5 else 'mm')
                    px = W / 2 + cx - w / 2 if al == 3 else (W / 2 + cx + w / 2 if al == 5 else W / 2 + cx)
                    draw.text((px, H / 2 + PAD - cy), t['text'], font=f,
                              fill=(255, 255, 255, 255), anchor=anchor)
            walk(child, cx, cy)

    walk(rt, 0, 0)
    info = None
    for _c, _ce, _ra in PIE_LIST:
        _n = _c
        while _n in PARENT:
            _n = PARENT[_n]
            if _n == rt:
                info = (_c, _ce, _ra)
                break
        if info:
            break
    if info:
        chart_rt, center, radius = info
        w, h = rt_size[chart_rt]
        ox = oy = 0.0
        node = chart_rt
        while node in PARENT and node != rt:
            node = PARENT[node]
            if node == rt:
                break
            ox += rt_ap[node][0]
            oy += rt_ap[node][1]
        ccx = ox + rt_ap[chart_rt][0]
        ccy = oy + rt_ap[chart_rt][1]
        minw = min(w, h)
        pcx = ccx - w / 2 + center[0] * w
        pcy = ccy - h / 2 + center[1] * h
        px = W / 2 + pcx
        py = H / 2 + PAD - pcy
        for rr, col in ((minw * radius[1], (255, 220, 90, 220)),
                        (minw * radius[0], (255, 220, 90, 160))):
            draw.ellipse([px - rr, py - rr, px + rr, py + rr], outline=col, width=2)
        draw.line([px - 7, py, px + 7, py], fill=(255, 90, 90, 255), width=1)
        draw.line([px, py - 7, px, py + 7], fill=(255, 90, 90, 255), width=1)
        d2 = ImageDraw.Draw(canvas)
        d2.text((px + 6, py + 4), 'pie', font=font(11), fill=(255, 220, 90, 255))
    return canvas


tiles = []
for label, rt in MODS:
    im = render(rt)
    d = ImageDraw.Draw(im)
    d.text((6, im.height - 15), label, font=font(13), fill=(120, 170, 240, 255))
    tiles.append((rt, im))

BG_H = 1104.0
W = 410
placed = []
for rt, im in tiles:
    ay = rt_ap[rt][1]
    h = rt_size[rt][1]
    frame_top = BG_H / 2 - (ay + h / 2)
    placed.append((int(round(frame_top)) - PAD, im))

H = max(t + im.height for t, im in placed)
out = Image.new('RGBA', (W, H), (7, 16, 40, 255))
for t, im in placed:
    out.alpha_composite(im, (0, t))
out.convert('RGB').save(OUT)
print('saved', OUT, out.size)
