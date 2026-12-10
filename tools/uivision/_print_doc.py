# -*- coding: utf-8 -*-
"""打印 prefab 里某个 MonoBehaviour 的 YAML 块。用法: _print_doc.py <prefab> <fileID> [nlines]"""
import re
import sys

path, fid = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 200
txt = open(path, encoding="utf-8-sig").read()
docs = re.split(r"(?m)^--- ", txt)
for d in docs:
    if d.startswith("!u!114 &" + fid):
        lines = d.split("\n")
        print("\n".join(lines[:n]))
        break
else:
    print("!! not found", fid)
