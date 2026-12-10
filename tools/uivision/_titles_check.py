# -*- coding: utf-8 -*-
import codecs
import io
import re

P = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(P, encoding='utf-8', newline='').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\n', raw))
segs = {}
for k, m in enumerate(ms):
    end = ms[k + 1].start() if k + 1 < len(ms) else len(raw)
    segs[int(m.group(2))] = (int(m.group(1)), raw[m.end():end])


def dec(s):
    try:
        return codecs.decode(s, 'unicode_escape')
    except Exception:
        return s


def name(go):
    return dec(re.search(r'm_Name: (.*)', segs[go][1]).group(1).strip())


def gof(rt):
    return int(re.search(r'm_GameObject: \{fileID: (-?\d+)\}', segs[rt][1]).group(1))


def comps(go):
    return [int(x) for x in re.findall(r'- component: \{fileID: (\d+)\}', segs[go][1])]


def kids(rt):
    b = segs[rt][1]
    seg = b.split('m_Children:')[1].split('m_Father')[0]
    return [int(x) for x in re.findall(r'- \{fileID: (\d+)\}', seg)]


for M in (1247260492479163340, 1247260492768694011, 3403028504062368698):
    print('=== module rt', M, 'go', gof(M))
    for ch in kids(M):
        g = gof(ch)
        txts = []
        for cc in comps(g):
            if 'm_FontData' in segs[cc][1]:
                t = re.search(r'm_Text: (.*)', segs[cc][1]).group(1).strip()
                txts.append((cc, dec(t.strip('"'))))
        print('   child rt', ch, 'go', g, repr(name(g)), txts)
