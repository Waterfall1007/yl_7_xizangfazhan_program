# -*- coding: utf-8 -*-
import io
import re

from PIL import Image

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])

C = 7009372430354049234
b = segs[C][1]
seg = b.split('m_Children:')[1].split('m_Father')[0]
kids = [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg)]
print('Content kids:', len(kids), kids)

for p in (r'Assets\UI\首页_slices\地点行底_白.png',):
    im = Image.open(p).convert('RGBA')
    px = list(im.getdata())
    a = sum(q[3] for q in px) / len(px)
    rgb = [sum(q[i] for q in px if q[3] > 10) / max(1, len([q for q in px if q[3] > 10])) for i in range(3)]
    print(p, im.size, 'alpha avg %.0f' % a, 'rgb', [round(v) for v in rgb])
    print('  guid', re.search(r'guid: (\w+)', io.open(p + '.meta', encoding='utf-8').read()).group(1))
