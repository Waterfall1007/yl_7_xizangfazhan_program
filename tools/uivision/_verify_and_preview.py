# -*- coding: utf-8 -*-
"""Verify the final tab-bar state and render the intended look next to the
runtime crop, so the user can see what the prefab should produce."""
import re, io, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', errors='replace').read()
docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
bm = {}
for i, (s, e) in enumerate(docs):
    end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
    m = re.match(r'--- !u!(\d+) &(\d+)', raw[s:e])
    bm[m.group(2)] = (s, end, m.group(1))


def field(bid, pat):
    s, e, _ = bm[bid]
    m = re.search(pat, raw[s:e])
    return m.groups() if m else None


print('=== final state ===')
for gid, label in (('6176006452920173093', u'设备列表 module'),
                   ('4833709806899159435', u'tab条_井巷'),
                   ('6744969455031905794', u'tab条_设备')):
    print('  %-16s m_IsActive=%s' % (label, field(gid, r'm_IsActive: (\d)')))
for tr, name in (('1257031062135985645', u'井巷工程 label'),
                 ('6630034513373001681', u'设备列表 label')):
    ap = field(tr, r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}')
    print('  %-16s label x=%s  -> bar-local centre %s' % (
        name, ap[0], float(ap[0]) + (108.35 if '井巷' in name else 311.8)))

# ---- preview ---------------------------------------------------------------
BAR = r'Assets\UI\安全集成平台_slices\视频监控-井巷工程.png'
bar = Image.open(BAR).convert('RGB')
canvas = bar.copy()
d = ImageDraw.Draw(canvas)
font = None
for cand in (r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf'):
    if os.path.exists(cand):
        font = ImageFont.truetype(cand, 16)
        break
for txt, cx in ((u'\u4e95\u5df7\u5de5\u7a0b', 102.0), (u'\u8bbe\u5907\u5217\u8868', 306.0)):
    if font:
        w = d.textlength(txt, font=font)
        d.text((cx - w / 2, 47 / 2 - 9), txt, font=font, fill=(235, 245, 255))

out_dir = r'tools\uivision\out'
os.makedirs(out_dir, exist_ok=True)
canvas.save(os.path.join(out_dir, 'expected_tabbar.png'))

# side by side with runtime crop (bar area of m05501: x 14..248, y 68..102)
rt = Image.open(r'C:\Users\63554\.local\state\billion-context\retrieve\img\session-398a3457-db3a-4bc0-94b7-ef0137ecdbb4\m05501-d6ddf966.png').convert('RGB')
crop = rt.crop((12, 66, 250, 104))
scale = 3
exp = canvas.resize((408 * scale, 47 * scale), Image.LANCZOS)
rtb = crop.resize((238 * scale, 38 * scale), Image.LANCZOS)
W = max(exp.width, rtb.width)
comp = Image.new('RGB', (W, exp.height + rtb.height + 30), (16, 20, 32))
comp.paste(exp, (0, 0))
comp.paste(rtb, (0, exp.height + 30))
comp.save(os.path.join(out_dir, 'compare_tabbar.png'))
print('preview written: expected_tabbar.png / compare_tabbar.png')
