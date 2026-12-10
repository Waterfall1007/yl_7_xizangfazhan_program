# -*- coding: utf-8 -*-
"""List tab-bar images and Changebuttons groups with paths, rects and scripts."""
import io, os, re, sys

ROOT = os.getcwd()
GUID_MAP = {}
for dp, dn, fn in os.walk(os.path.join(ROOT, 'Assets')):
    for f in fn:
        if f.endswith('.meta'):
            p = os.path.join(dp, f)
            try:
                g = re.search(r'^guid: (\w+)', io.open(p, encoding='utf-8', errors='replace').read(), re.M)
            except Exception:
                continue
            if g:
                GUID_MAP[g.group(1)] = os.path.relpath(p[:-5], ROOT)

# sprite guid -> file name
SPR = {}
for g, f in GUID_MAP.items():
    if f.lower().endswith('.png') or f.lower().endswith('.jpg'):
        SPR[g] = os.path.basename(f)


def blocks(path):
    raw = io.open(path, encoding='utf-8', errors='replace').read()
    out = {}
    for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', raw, re.S):
        out[m.group(2)] = (int(m.group(1)), m.group(3))
    return out


def main():
    path = sys.argv[1]
    B = blocks(path)
    names, go_of_tr, tr_of_go, parent = {}, {}, {}, {}
    for gid, (cls, b) in B.items():
        if cls == 1:
            m = re.search(r'm_Name: (.*)', b)
            names[gid] = m.group(1).strip() if m else '?'
    for gid, (cls, b) in B.items():
        if cls in (4, 224):
            g = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            f = re.search(r'm_Father: \{fileID: (\d+)\}', b)
            if g:
                go_of_tr[g.group(1)] = gid
                tr_of_go[gid] = g.group(1)
            parent[gid] = f.group(1) if f else '0'

    def pathof(tr):
        parts, t = [], tr
        while t and t != '0':
            parts.append(names.get(tr_of_go.get(t), '?'))
            t = parent.get(t, '0')
        return '/'.join(reversed(parts))

    def scripts_of(go):
        out = []
        for gid, (cls, b) in B.items():
            if cls != 114:
                continue
            g = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            if not g or g.group(1) != go or 'm_Text:' in b:
                continue
            sm = re.search(r'm_Script: \{fileID: \d+, guid: (\w+)', b)
            out.append(os.path.basename(GUID_MAP.get(sm.group(1), '?')) if sm else 'MB?')
        return out

    print('=== bar images ===')
    for gid, (cls, b) in B.items():
        if cls != 114 or 'm_Sprite:' not in b:
            continue
        m = re.search(r'm_Sprite: \{fileID: \d+, guid: (\w+)', b)
        nm = SPR.get(m.group(1), '?') if m else 'None'
        if '视频监控' not in nm:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)
        tr = go_of_tr.get(go)
        rt = B.get(tr, (0, ''))[1]
        ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
        sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
        al = re.search(r'm_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}', b)
        gob = B.get(go, (0, ''))[1]
        act = re.search(r'm_IsActive: (\d)', gob)
        print('  %-58s act=%s ap=(%s,%s) sd=(%s,%s) a=%s  %s' % (
            pathof(tr), act.group(1) if act else '?',
            ap.group(1) if ap else '?', ap.group(2) if ap else '?',
            sd.group(1) if sd else '?', sd.group(2) if sd else '?',
            al.group(4) if al else '?', ','.join(scripts_of(go))))

    print('=== Changebuttons* ===')
    for gid, (cls, b) in B.items():
        if cls != 1:
            continue
        nm = names.get(gid, '')
        if not nm.startswith('Changebuttons'):
            continue
        tr = go_of_tr.get(gid)
        rt = B.get(tr, (0, ''))[1]
        ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
        sd = re.search(r'm_SizeDelta: \{x: ([-\d.]+), y: ([-\d.]+)\}', rt)
        act = re.search(r'm_IsActive: (\d)', b)
        kids = [names.get(tr_of_go.get(t), '?') for t, p in parent.items() if p == tr]
        print('  %-52s act=%s ap=(%s,%s) sd=(%s,%s) kids=%s scripts=%s' % (
            pathof(tr), act.group(1) if act else '?',
            ap.group(1) if ap else '?', ap.group(2) if ap else '?',
            sd.group(1) if sd else '?', sd.group(2) if sd else '?',
            kids, scripts_of(gid)))


main()
