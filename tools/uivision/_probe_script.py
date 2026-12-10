#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Find which GameObjects in a prefab carry a given MonoBehaviour script guid.

Usage: python _probe_script.py <prefab> <script-guid> [...more guids]
"""
import re, io, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def un(s):
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        s = s[1:-1]
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)


def main():
    p = sys.argv[1]
    guids = [g.lower() for g in sys.argv[2:]]
    t = io.open(p, encoding="utf-8", errors="replace").read()
    docs = {}
    for m in re.finditer(r"^--- !u!(\d+) &(\d+)(.*?)\n(.*?)(?=^--- !u!|\Z)", t, re.M | re.S):
        docs[m.group(2)] = (int(m.group(1)), m.group(4))
    for fid, (cls, body) in docs.items():
        if cls != 114:
            continue
        ms = re.search(r"m_Script:\s*\{fileID:\s*-?\d+,\s*guid:\s*([0-9a-f]{32})", body)
        if not ms or ms.group(1) not in guids:
            continue
        g = re.search(r"m_GameObject:\s*\{fileID:\s*(\d+)\}", body)
        go = docs.get(g.group(1)) if g else None
        nm = un(re.search(r"m_Name:\s*(.*)", go[1]).group(1)) if go else "?"
        print("%s  ->  GO %r (fid %s)  comp %s" % (ms.group(1), nm, g.group(1) if g else "?", fid))


if __name__ == "__main__":
    main()
