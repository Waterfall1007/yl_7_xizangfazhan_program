# -*- coding: utf-8 -*-
"""Dump ButtonManager_New / ButtonManager blocks with sprite names and resolved events."""
import io, os, re, sys

ROOT = os.getcwd()
GUID_MAP, SPR = {}, {}
for dp, dn, fn in os.walk(os.path.join(ROOT, 'Assets')):
    for f in fn:
        if f.endswith('.meta'):
            p = os.path.join(dp, f)
            try:
                g = re.search(r'^guid: (\w+)', io.open(p, encoding='utf-8', errors='replace').read(), re.M)
            except Exception:
                continue
            if g:
                rel = os.path.relpath(p[:-5], ROOT)
                GUID_MAP[g.group(1)] = rel
                if rel.lower().endswith(('.png', '.jpg', '.tga')):
                    SPR[g.group(1)] = os.path.basename(rel)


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

    def pathof_tr(tr):
        parts, t = [], tr
        while t and t != '0':
            parts.append(names.get(tr_of_go.get(t), '?'))
            t = parent.get(t, '0')
        return '/'.join(reversed(parts))

    def pathof_go(go):
        tr = go_of_tr.get(go)
        return pathof_tr(tr) if tr else '?'

    def spr(guid):
        return SPR.get(guid, '?' + guid[:8]) if guid else 'None'

    for gid, (cls, b) in B.items():
        if cls != 114:
            continue
        sm = re.search(r'm_Script: \{fileID: \d+, guid: (\w+)', b)
        if not sm:
            continue
        script = os.path.basename(GUID_MAP.get(sm.group(1), '?'))
        if 'ButtonManager' not in script:
            continue
        go = re.search(r'm_GameObject: \{fileID: (\d+)\}', b).group(1)
        print('--- %s  [%s]  guid=%s' % (pathof_go(go), script, gid))
        for key in ('isDefaultExcludeOtherButtons', 'isSelectedState', 'useParentTranform'):
            m = re.search(key + r': (\d)', b)
            if m:
                print('    %-28s %s' % (key, m.group(1)))
        for key in ('onSelectUI', 'onDeselectUI', 'iconOnSelect', 'iconOnDeselect', 'parentRectTransform'):
            m = re.search(key + r': \{fileID: (-?\d+)(?:, guid: (\w+))?', b)
            if m:
                print('    %-28s %s' % (key, spr(m.group(2))))
        for ev in ('OnSelectEvent', 'OnDeselectEvent'):
            m = re.search(r'^  ' + ev + r':\n(.*?)(?=^  \w)', b, re.S | re.M)
            if not m:
                continue
            calls = re.findall(r'm_Target: \{fileID: (-?\d+)\}.*?m_MethodName: (\w+).*?m_Mode: (\d)', m.group(1), re.S)
            print('    %-28s %d call(s)' % (ev, len(calls)))
            for tgt, meth, mode in calls:
                print('        -> %s  %s()' % (pathof_go(tgt) if tgt != '0' else 'None', meth))
        # children of this go
        tr = go_of_tr.get(go)
        kids = [names.get(tr_of_go.get(t), '?') for t, p in parent.items() if p == tr]
        print('    children: %s' % kids)


main()
