# -*- coding: utf-8 -*-
"""核对 tab 底图归属：打印几个节点的 Image sprite 文件名，并统计两张候选切图的左右亮度。"""
import io, os, re

from PIL import Image
import numpy as np

PREFAB = r"Assets\UIPerfabs\人员panel.prefab"
ROOT = r"C:\Users\63554\Desktop\unity project\yl_7_xizangfazhan_program"
IDX = os.path.join(ROOT, "tools", "uivision", "out", "guid_index.json")

t = io.open(PREFAB, encoding="utf-8").read()
docs = {}
for m in re.finditer(r"^--- !u!(\d+) &(\d+).*?(?=^--- !u!|\Z)", t, re.S | re.M):
    docs[m.group(2)] = [m.group(1), m.group(0)]

def unesc(s):
    return re.sub(r"\\u([0-9A-Fa-f]{4})", lambda x: chr(int(x.group(1), 16)), s)

tr, go = {}, {}
for fid, (c, b) in docs.items():
    if c in ("224", "4"):
        tr[fid] = dict(go=re.search(r"m_GameObject: \{fileID: (\d+)\}", b).group(1),
                       father=(re.search(r"m_Father: \{fileID: (\d+)\}", b) or [None, "0"])[1])
    elif c == "1":
        go[fid] = unesc(re.search(r"m_Name: (.*)", b).group(1).strip())

def find(n, father=None):
    for fid, d in tr.items():
        if n in go[d["go"]] and (father is None or d["father"] == father):
            return fid
    return None

def sprite_guid(tfid):
    gb = docs[tr[tfid]["go"]][1]
    for c in re.findall(r"fileID: (\d+)", (re.search(r"m_Component:(.*?)\n  m_Layer", gb, re.S) or [None, ""])[1] or ""):
        if c not in docs:
            continue
        m = re.search(r"m_Sprite: \{fileID: -?\d+(?:, guid: ([0-9a-f]+))?", docs[c][1])
        if m and "m_Sprite:" in docs[c][1]:
            return m.group(1) or "(none)"
    return "(no image)"

import json
idx = json.load(io.open(IDX, encoding="utf-8-sig"))

bg = find("bg", find("Left"))
for nm in ("tab条", "井巷List", "人员List"):
    r = find(nm, bg)
    print("%-8s sprite=%s" % (nm, idx.get(sprite_guid(r), sprite_guid(r))))
    if r and nm != "tab条":
        tt = find("tab条", r)
        if tt:
            print("         inner tab条 sprite=%s" % idx.get(sprite_guid(tt), sprite_guid(tt)))

for f in ("视频监控-井巷工程.png", "视频监控-设备列表.png"):
    im = Image.open(os.path.join(ROOT, "Assets", "UI", "安全集成平台_slices", f)).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    lum = (a[..., :3] * a[..., 3:] / 255.0).mean(axis=2)
    h, w = lum.shape
    print("%-28s 左半=%.1f  右半=%.1f" % (f, lum[:, :w // 2].mean(), lum[:, w // 2:].mean()))
