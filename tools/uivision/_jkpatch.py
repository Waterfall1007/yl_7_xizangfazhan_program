# -*- coding: utf-8 -*-
"""Small YAML surgery helpers for prefab rects that apply_rect cannot express.

ops:
  --pos TR x y          rewrite m_AnchoredPosition of a RectTransform
  --size TR x y         rewrite m_SizeDelta
  --order PARENT c1,c2  rewrite m_Children order of PARENT and fix each child's m_RootOrder
"""
import argparse
import io
import re


def doc_span(raw, fid):
    start = raw.index('--- !u!224 &%s' % fid)
    nxt = raw.find('--- !u!', start + 10)
    return start, (len(raw) if nxt < 0 else nxt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('prefab')
    ap.add_argument('--pos', nargs=3, action='append', default=[])
    ap.add_argument('--size', nargs=3, action='append', default=[])
    ap.add_argument('--order', nargs=2, action='append', default=[])
    a = ap.parse_args()

    raw = io.open(a.prefab, encoding='utf-8', errors='replace').read()

    for fid, x, y in a.pos:
        s, e = doc_span(raw, fid)
        body = raw[s:e]
        body2 = re.sub(r'm_AnchoredPosition: \{x: [^,]+, y: [^}]+\}',
                       'm_AnchoredPosition: {x: %s, y: %s}' % (x, y), body, count=1)
        assert body2 != body, 'no anchored position for %s' % fid
        raw = raw[:s] + body2 + raw[e:]

    for fid, x, y in a.size:
        s, e = doc_span(raw, fid)
        body = raw[s:e]
        body2 = re.sub(r'm_SizeDelta: \{x: [^,]+, y: [^}]+\}',
                       'm_SizeDelta: {x: %s, y: %s}' % (x, y), body, count=1)
        assert body2 != body, 'no size delta for %s' % fid
        raw = raw[:s] + body2 + raw[e:]

    for parent, order in a.order:
        kids = [k.strip() for k in order.split(',')]
        s, e = doc_span(raw, parent)
        body = raw[s:e]
        m = re.search(r'(  m_Children:\n)((?:  - \{fileID: \d+\}\n)+)', body)
        assert m, 'no children list for %s' % parent
        cur = re.findall(r'fileID: (\d+)', m.group(2))
        assert set(cur) == set(kids), 'children mismatch %s vs %s' % (cur, kids)
        new = ''.join('  - {fileID: %s}\n' % k for k in kids)
        body = body[:m.start(2)] + new + body[m.end(2):]
        raw = raw[:s] + body + raw[e:]
        # keep m_RootOrder in step with the new order
        for i, k in enumerate(kids):
            cs, ce = doc_span(raw, k)
            cbody = raw[cs:ce]
            cbody = re.sub(r'm_RootOrder: \d+', 'm_RootOrder: %d' % i, cbody, count=1)
            raw = raw[:cs] + cbody + raw[ce:]

    io.open(a.prefab, 'w', encoding='utf-8', newline='\n').write(raw)
    print('patched %s' % a.prefab)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
