# -*- coding: utf-8 -*-
"""Print component stack (with resolved script file names) for a subtree of a prefab."""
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

CLS = {4: 'Transform', 224: 'RectTransform', 222: 'CanvasRenderer', 223: 'Canvas',
       95: 'Animator', 212: 'SpriteRenderer', 225: 'CanvasGroup', 114: 'MB'}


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
    kids = {}
    for tr, fa in parent.items():
        if fa != '0':
            kids.setdefault(fa, []).append(tr)

    target = sys.argv[2]
    root_tr = None
    for gid, (cls, b) in B.items():
        if cls in (4, 224) and names.get(tr_of_go.get(gid)) == target:
            root_tr = gid
            break
    if root_tr is None:
        print('not found:', target)
        return

    def comps_of(go):
        out = []
        for gid, (cls, b) in B.items():
            if cls in (1, 4, 224):
                continue
            g = re.search(r'm_GameObject: \{fileID: (\d+)\}', b)
            if not g or g.group(1) != go:
                continue
            if cls == 114:
                if 'm_Text:' in b:
                    t = re.search(r'm_Text: (.*)', b)
                    a = re.search(r'm_Alignment: (\d)', b)
                    out.append('Text("%s",align=%s)' % (t.group(1) if t else '', a.group(1) if a else '?'))
                else:
                    sm = re.search(r'm_Script: \{fileID: \d+, guid: (\w+)', b)
                    out.append('MB:' + GUID_MAP.get(sm.group(1), '?' + sm.group(1)) if sm else 'MB?')
            else:
                out.append(CLS.get(cls, 'cls%d' % cls))
        return out

    def walk(tr, depth):
        go = tr_of_go.get(tr)
        cs = comps_of(go)
        print('%s%s  [%s]' % ('  ' * depth, names.get(go, '?'), ' | '.join(cs) if cs else '-'))
        for k in kids.get(tr, []):
            walk(k, depth + 1)

    walk(root_tr, 0)


main()
