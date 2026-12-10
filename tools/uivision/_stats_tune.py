# -*- coding: utf-8 -*-
"""Tune the stats module: hide the borrowed header bar, left-align the title, fix units."""
import re, io, shutil, os

PREFAB = r'Assets\UIPerfabs\环境panel.prefab'
BACKUP = r'_backups\uivision\环境panel.prefab.before_stats_tune'
if not os.path.exists(BACKUP):
    shutil.copy2(PREFAB, BACKUP)

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [{'hdr': m.group(0), 'start': m.end(),
         'end': ms[k + 1].start() if k + 1 < len(ms) else len(txt),
         'cls': int(m.group(1)), 'id': int(m.group(2))} for k, m in enumerate(ms)]
for s in segs:
    s['body'] = txt[s['start']:s['end']]


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        import codecs
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


def setf(body, name, value):
    return re.sub(r'(\n(?:  )?' + name + r': ).*', lambda m: m.group(1) + value, body, count=1)


go_name = {}
for s in segs:
    if s['cls'] == 1:
        go_name[s['id']] = dec(field(s['body'], 'm_Name'))

HDR_GO = 7297752868804838750      # Image (1)  borrowed header bar
TITLE_GO = 3446608594636026212    # GameObject (1) holder
TITLE_TEXT_GO = 829555917588013363
UNITS = {1962429811965059704: 'm/s',       # 风速
         6745383796620217285: 'ppm',       # 一氧化碳
         6821249304321351986: '%',         # 氧气
         528630142340040040: 'kPa'}        # 风压

for s in segs:
    g = gid_of(field(s['body'], 'm_GameObject'))
    if s['cls'] == 1 and s['id'] == HDR_GO:
        s['body'] = setf(s['body'], 'm_IsActive', '0')
    elif s['cls'] == 224 and g == TITLE_GO:
        s['body'] = setf(s['body'], 'm_AnchoredPosition', '{x: 0, y: 200}')
        s['body'] = setf(s['body'], 'm_SizeDelta', '{x: 390, y: 40}')
    elif s['cls'] == 224 and g == TITLE_TEXT_GO:
        s['body'] = setf(s['body'], 'm_SizeDelta', '{x: 380, y: 40}')
    elif s['cls'] == 114 and g == TITLE_TEXT_GO and 'm_FontData:' in s['body']:
        s['body'] = re.sub(r'(\n    m_FontSize: )\d+', lambda m: m.group(1) + '20', s['body'], count=1)
        s['body'] = re.sub(r'(\n    m_Alignment: )\d+', lambda m: m.group(1) + '3', s['body'], count=1)
    elif s['cls'] == 114 and g in UNITS and 'm_Text:' in s['body']:
        s['body'] = re.sub(r'(\n  m_Text: ).*', lambda m: m.group(1) + UNITS[g], s['body'], count=1)

out = []
pos = 0
for s in segs:
    out.append(txt[pos:s['start']])
    out.append(s['body'])
    pos = s['end']
out.append(txt[pos:])
io.open(PREFAB, 'w', encoding='utf-8', newline='').write(''.join(out))
print('tuned')
