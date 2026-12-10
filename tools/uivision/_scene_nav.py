# -*- coding: utf-8 -*-
import re, sys
p = 'Assets/XiZang/Scenes/xz.unity'
s = open(p, encoding='utf-8', errors='ignore').read()

def doc_at(pos):
    st = s.rfind('--- !u!', 0, pos); en = s.find('--- !u!', pos)
    return s[st:en if en > 0 else len(s)], st

def go_name(go_fid):
    m = re.search(r'--- !u!1 &%s\n(.*?)(?=\n--- !u!|\Z)' % go_fid, s, re.S)
    if not m: return '?'
    n = re.search(r'm_Name: (.*)', m.group(1))
    return n.group(1) if n else '?'

for guid, tag in [('488511002e7b41645accffc0ad970308','monitor_a'),('b6fc3f56c1f2bbf44a15c8b125cd352e','comms_a')]:
    hits = [m.start() for m in re.finditer(guid, s)]
    print('%s: %d refs' % (tag, len(hits)))
    for h in hits[:2]:
        d, st = doc_at(h)
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', d)
        tr = re.search(r'^--- !u!224 &(\d+)', d, re.M)
        print('  doc kind', d.split('\n')[0], 'tr', tr.group(1) if tr else '?',
              'go', go.group(1) if go else '?', 'name', go_name(go.group(1)) if go else '?')
        # parent
        m = re.search(r'm_Father: \{fileID: (\d+)\}', d)
        print('   father tr', m.group(1) if m else '?')
        # root ordering
        m = re.search(r'm_RootOrder: (\d+)', d)
        if m: print('   rootOrder', m.group(1))
