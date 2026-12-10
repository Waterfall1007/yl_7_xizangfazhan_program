# -*- coding: utf-8 -*-
"""Pie chart: align centre with the rotating decoration, shrink, vertical legend, Chinese font."""
import io
import re
import shutil

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_pie_fix'
FONT = '{fileID: 12800000, guid: fe47bb662c1f10f48b50781dd659c9a9, type: 0}'   # Alibaba PuHuiTi Regular
FONT_NAME = 'Alibaba-PuHuiTi-Regular'

RING = 1247260491505665654      # 报警类型统计 RingChart component
LINE = 4472692129991672076      # 历史报警次数统计 chart component

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', txt))
heads = [txt[m.start():m.end()] for m in ms]
bodies = []
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(txt)
    bodies.append(txt[m.end():end])

idx = {int(m.group(2)): k for k, m in enumerate(ms)}
shutil.copyfile(PREFAB, BACKUP)


def edit(seg_id, fn):
    k = idx[seg_id]
    new = fn(bodies[k])
    assert new != bodies[k], 'no change for %d' % seg_id
    bodies[k] = new


def set_list(body, key, vals, indent='      '):
    pat = re.compile(r'(\n' + indent + key + r':\n)((?:' + indent + r'- [^\n]*\n)+)')
    m = pat.search(body)
    assert m, 'list %s not found' % key
    return body[:m.start()] + m.group(1) + ''.join(indent + '- %s\n' % v for v in vals) + body[m.end():]


def slice_between(body, start_key, end_key, fn):
    i = body.index(start_key)
    j = body.index(end_key, i)
    seg = fn(body[i:j])
    assert seg != body[i:j], 'slice %s unchanged' % start_key
    return body[:i] + seg + body[j:]


def legend_edit(seg):
    assert '    m_Orient: 0' in seg, 'legend orient line not found'
    assert '    m_ItemGap: 18' in seg, 'legend gap line not found'
    assert '      m_Font: {fileID: 0}' in seg, 'legend font line not found'
    seg = seg.replace('    m_Orient: 0', '    m_Orient: 1', 1)
    seg = seg.replace('    m_ItemGap: 18', '    m_ItemGap: 14', 1)
    seg = seg.replace('      m_Font: {fileID: 0}', '      m_Font: ' + FONT, 1)
    return seg


def theme_edit(seg):
    seg2 = re.sub(r'm_FontName: [^\n]*', 'm_FontName: ' + FONT_NAME, seg, count=1)
    seg2 = re.sub(r'\n    m_Font: \{[^\n]*\}', '\n    m_Font: ' + FONT, seg2, count=1)
    assert seg2 != seg, 'theme font unchanged'
    return seg2


# serie centre / radius: decoration centre (-55.3,-2.5) + crosshair offset (+3.75,-0.75)
# chart rt 386x275 at (0,-168) -> chartX=-193, chartY=-137.5
edit(RING, lambda b: set_list(b, 'm_Center', ['0.3665', '0.4973']))
edit(RING, lambda b: set_list(b, 'm_Radius', ['0.15', '0.2']))
edit(RING, lambda b: slice_between(b, 'm_Legends:', 'm_Tooltips:', legend_edit))
edit(RING, lambda b: slice_between(b, 'm_Theme:', 'm_ContrastColor:', theme_edit))
edit(LINE, lambda b: slice_between(b, 'm_Theme:', 'm_ContrastColor:', theme_edit))

out = txt[:ms[0].start()] + ''.join(h + b for h, b in zip(heads, bodies))
assert out.startswith('%YAML 1.1')
assert out.count('--- !u!') == txt.count('--- !u!')
io.open(PREFAB, 'w', encoding='utf-8', newline='\n').write(out)
print('segments', len(ms), 'backup', BACKUP)

for label, sid in (('RING', RING), ('LINE', LINE)):
    body = bodies[idx[sid]]
    for key in ('m_Center', 'm_Radius'):
        m = re.search(r'\n      ' + key + r':\n((?:      - [^\n]*\n)+)', body)
        if m:
            print(label, key, [x.strip('- ').strip() for x in m.group(1).strip().split('\n')])
    m = re.search(r'\n    m_Orient: (\d+)', body)
    if m:
        print(label, 'orient', m.group(1))
    m = re.search(r'\n    m_ItemGap: (\d+)', body)
    if m:
        print(label, 'itemGap', m.group(1))
    print(label, 'font', FONT in body, FONT_NAME in body)
