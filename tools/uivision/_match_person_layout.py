# -*- coding: utf-8 -*-
"""Copy 人员panel's tab-label layout (alignment / offset / colour / size) onto
环境panel's two tab labels, then render both bars for comparison."""
import re, io, os, codecs
from PIL import Image, ImageDraw, ImageFont

ENV = r'Assets\UIPerfabs\环境panel.prefab'
PER = r'Assets\UIPerfabs\人员panel.prefab'
BAR_ENV = r'Assets\UI\安全集成平台_slices\视频监控-井巷工程.png'
BAR_PER = r'Assets\UI\安全集成平台_slices\视频监控-设备列表.png'

# reference values taken from 人员panel's Changebuttons labels
REF_LEFT = dict(align='3', fs='16', color='0.819608,0.870588,0.937255,1',
                apx='16.65', sdx='-96.7')
REF_RIGHT = dict(align='3', fs='16', color='0.819608,0.870588,0.937255,1',
                 apx='15.7', sdx='-97')

raw = io.open(ENV, encoding='utf-8', errors='replace').read()
docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
bm = {}
for i, (s, e) in enumerate(docs):
    end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
    m = re.match(r'--- !u!(\d+) &(\d+)', raw[s:e])
    bm[m.group(2)] = (s, end, m.group(1))


def reindex():
    global docs, bm
    docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
    bm = {}
    for i, (s, e) in enumerate(docs):
        end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
        m = re.match(r'--- !u!(\d+) &(\d+)', raw[s:e])
        bm[m.group(2)] = (s, end, m.group(1))


def patch(comp_id, ref, name):
    """comp_id: the Text (114) component; rect lives on the sibling RectTransform."""
    global raw
    s, e, cls = bm[comp_id]
    seg = raw[s:e]
    before = {}
    for key, pat in (('align', r'(m_Alignment: )(\d)'),
                     ('fs', r'(m_FontSize: )([-\d.]+)'),
                     ('color', r'(m_Color: \{r: [-\d.]+, g: [-\d.]+, b: [-\d.]+, a: [-\d.]+\})')):
        m = re.search(pat, seg)
        before[key] = m.group(0) if m else None
    seg2 = re.sub(r'(m_Alignment: )\d', r'\g<1>' + ref['align'], seg, count=1)
    seg2 = re.sub(r'(m_FontSize: )[-\d.]+', r'\g<1>' + ref['fs'], seg2, count=1)
    r, g, b, a = ref['color'].split(',')
    seg2 = re.sub(r'm_Color: \{r: [-\d.]+, g: [-\d.]+, b: [-\d.]+, a: [-\d.]+\}',
                  'm_Color: {r: %s, g: %s, b: %s, a: %s}' % (r, g, b, a), seg2, count=1)
    raw = raw[:s] + seg2 + raw[e:]
    reindex()
    print('%-8s %s -> align=%s fs=%s' % (name, before, ref['align'], ref['fs']))


# Text components of the two Changebuttons labels (found earlier)
patch('4582562650763305552', REF_LEFT, u'井巷工程')
patch('2349233639911346097', REF_RIGHT, u'设备列表')

# label rects
for tr, ref, name in (('1257031062135985645', REF_LEFT, u'井巷工程 rect'),
                      ('6630034513373001681', REF_RIGHT, u'设备列表 rect')):
    s, e, cls = bm[tr]
    seg = raw[s:e]
    m = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', seg)
    print('%-14s ap before %s' % (name, m.groups() if m else None))
    seg = re.sub(r'(m_AnchoredPosition: \{x: )[-0-9.]+', r'\g<1>' + ref['apx'], seg, count=1)
    seg = re.sub(r'(m_SizeDelta: \{x: )[-0-9.]+', r'\g<1>' + ref['sdx'], seg, count=1)
    raw = raw[:s] + seg + raw[e:]
    reindex()

io.open(ENV, 'w', encoding='utf-8', newline='').write(raw)
os.utime(ENV, None)
print('written', len(raw))

# ---------------- preview ----------------
BAR_W, BAR_H = 408, 47
FONT = None
for cand in (r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf'):
    if os.path.exists(cand):
        FONT = ImageFont.truetype(cand, 16)
        break


def draw_bar(path, labels):
    im = Image.open(path).convert('RGB')
    d = ImageDraw.Draw(im)
    for txt, box_l, box_r in labels:
        w = d.textlength(txt, font=FONT)
        d.text((box_l, BAR_H / 2 - 9), txt, font=FONT, fill=(209, 222, 239))
    return im


# 环境panel: buttons at 108.35 / 311.8, label box = 120 wide, MiddleLeft, ap x 16.65 / 15.7
env_lbls = [(u'\u4e95\u5df7\u5de5\u7a0b', 108.35 + 16.65 - 60, 0),
            (u'\u8bbe\u5907\u5217\u8868', 311.8 + 15.7 - 60, 0)]
per_lbls = [(u'\u4e95\u5df7\u5de5\u7a0b', 108.35 + 16.65 - 60, 0),
            (u'\u4eba\u5458\u5217\u8868', 311.8 + 15.7 - 60, 0)]

a = draw_bar(BAR_ENV, env_lbls)
b = draw_bar(BAR_PER, per_lbls)
S = 3
out = Image.new('RGB', (BAR_W * S, (BAR_H * 2 + 18) * S), (14, 18, 30))
out.paste(a.resize((BAR_W * S, BAR_H * S), Image.LANCZOS), (0, 0))
out.paste(b.resize((BAR_W * S, BAR_H * S), Image.LANCZOS), (0, (BAR_H + 18) * S))
os.makedirs(r'tools\uivision\out', exist_ok=True)
out.save(r'tools\uivision\out\env_vs_person.png')
print('preview: env(top) vs person(bottom)')
