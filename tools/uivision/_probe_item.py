# -*- coding: utf-8 -*-
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])


def gof(rt):
    return int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', segs[rt][1]).group(1))


print('chart comp owner', gof(4472692129991672076), '(expect 9165228032818489483)')
print('ring comp owner', gof(1247260491505665654), '(expect 1247260491505665641)')
item = 5130761285452583420
b = segs[item][1]
seg = b.split('m_Children:')[1].split('m_Father')[0]
kids = [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg)]
print('item(1) children:', len(kids))
for ch in kids:
    cb = segs[ch][1]
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', cb)
    sd = re.search(r'm_SizeDelta: \{x: ([-\d.e]+), y: ([-\d.e]+)\}', cb)
    t = ''
    for cc in [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[gof(ch)][1])]:
        if 'm_FontData' in segs[cc][1]:
            tt = re.search(r'm_Text: (.*)', segs[cc][1]).group(1).strip().strip('"')
            if '\\u' in tt:
                tt = tt.encode('latin-1', 'backslashreplace').decode('unicode_escape')
            t = '%s [%d]' % (tt, cc)
    print('  rt', ch, 'ap(%s,%s) sd(%s,%s)' % (ap.group(1), ap.group(2), sd.group(1), sd.group(2)), t)
