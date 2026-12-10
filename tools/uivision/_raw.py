# -*- coding: utf-8 -*-
"""Dump raw YAML of every component of GOs whose name matches exactly."""
import re, io, codecs, sys

PREFAB = sys.argv[1]
NAME = sys.argv[2]
MAXLEN = int(sys.argv[3]) if len(sys.argv) > 3 else 2000

txt = io.open(PREFAB, encoding='utf-8', errors='replace').read()
ms = list(re.finditer(r'--- !u!(\d+) &(\d+)\r?\n', txt))
segs = [(m.group(0), txt[m.end(): ms[k + 1].start() if k + 1 < len(ms) else len(txt)]) for k, m in enumerate(ms)]


def hid(h):
    return int(re.search(r'&(\d+)', h).group(1))


def gid_of(s):
    m = re.search(r'fileID: (-?\d+)', s or '')
    return int(m.group(1)) if m else None


def field(b, n):
    m = re.search(r'\n  ' + n + r': (.*)', b)
    return m.group(1).strip() if m else None


def dec(nm):
    if nm is None:
        return None
    if len(nm) > 1 and nm[0] == '"' and nm[-1] == '"':
        nm = nm[1:-1]
    if '\\u' in nm:
        nm = codecs.decode(nm, 'unicode_escape')
    return nm


names = {}
for hdr, body in segs:
    if hdr.startswith('--- !u!1 &'):
        names[hid(hdr)] = dec(field(body, 'm_Name'))

targets = [g for g, n in names.items() if n == NAME]
print('matched GOs:', targets)
for hdr, body in segs:
    g = gid_of(field(body, 'm_GameObject'))
    if g in targets:
        print('=====', hdr.strip(), 'GO', g)
        print(body[:MAXLEN])
