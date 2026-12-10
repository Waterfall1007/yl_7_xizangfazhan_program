# -*- coding: utf-8 -*-
"""Transform-aware SVG shape bbox dump: python _svgbox.py SVG [x0,y0,x1,y1] [minarea]"""
import re
import sys
import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/2000/svg}'


def parse_transform(t):
    m = [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    if not t:
        return m
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', t):
        a = [float(v) for v in re.findall(r'[-+]?[\d.]+(?:e[-+]?\d+)?', args)]
        if name == 'translate':
            tx = a[0]
            ty = a[1] if len(a) > 1 else 0.0
            m = mul(m, [1, 0, 0, 1, tx, ty])
        elif name == 'scale':
            sx = a[0]
            sy = a[1] if len(a) > 1 else sx
            m = mul(m, [sx, 0, 0, sy, 0, 0])
        elif name == 'matrix' and len(a) == 6:
            m = mul(m, a)
        elif name == 'rotate':
            import math
            ang = math.radians(a[0])
            c, s = math.cos(ang), math.sin(ang)
            m = mul(m, [c, s, -s, c, 0, 0])
    return m


def mul(m, n):
    a, b, c, d, e, f = m
    A, B, C, D, E, F = n
    return [a * A + c * B, b * A + d * B, a * C + c * D, b * C + d * D,
            a * E + c * F + e, b * E + d * F + f]


def apply(m, x, y):
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f


def nums(s):
    return [float(v) for v in re.findall(r'[-+]?[\d.]+(?:[eE][-+]?\d+)?', s)]


def bbox_of(el, m):
    tag = el.tag.replace(NS, '')
    out = None
    if tag == 'rect':
        x = float(el.get('x', 0)); y = float(el.get('y', 0))
        w = float(el.get('width', 0)); h = float(el.get('height', 0))
        pts = [apply(m, x, y), apply(m, x + w, y), apply(m, x, y + h), apply(m, x + w, y + h)]
        out = pts
    elif tag == 'image':
        x = float(el.get('x', 0)); y = float(el.get('y', 0))
        w = float(el.get('width', 0)); h = float(el.get('height', 0))
        pts = [apply(m, x, y), apply(m, x + w, y), apply(m, x, y + h), apply(m, x + w, y + h)]
        out = pts
    elif tag in ('circle', 'ellipse'):
        cx = float(el.get('cx', 0)); cy = float(el.get('cy', 0))
        r = float(el.get('r', 0) or 0)
        rx = float(el.get('rx', r) or r); ry = float(el.get('ry', r) or r)
        pts = [apply(m, cx - rx, cy - ry), apply(m, cx + rx, cy + ry)]
        out = pts
    elif tag in ('path', 'polygon', 'polyline'):
        d = el.get('d', '') if tag == 'path' else el.get('points', '')
        v = nums(d)
        if len(v) >= 2:
            pts = []
            # crude: pairs of numbers as absolute coords, ignoring command letters
            for i in range(0, len(v) - 1, 2):
                pts.append(apply(m, v[i], v[i + 1]))
            out = pts
    if not out:
        return None
    xs = [p[0] for p in out]; ys = [p[1] for p in out]
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


def main():
    svg = sys.argv[1]
    reg = [float(v) for v in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
    mina = float(sys.argv[3]) if len(sys.argv) > 3 else 200
    tree = ET.parse(svg)
    root = tree.getroot()
    rows = []

    def walk(el, m, depth):
        m2 = mul(m, parse_transform(el.get('transform')))
        bb = bbox_of(el, m2)
        if bb:
            tag = el.tag.replace(NS, '')
            fill = el.get('fill', '')
            if fill.startswith('url('):
                fill = 'url#' + re.sub(r'^url\(#|\)$', '', fill)
            op = el.get('opacity') or el.get('fill-opacity') or ''
            href = el.get('{http://www.w3.org/1999/xlink}href') or ''
            if href.startswith('data:') or len(href) > 60:
                href = 'img'
            if op and float(op) < 0.9:
                fill += ' op=%s' % op
            rows.append((bb[1], bb[0], tag, bb[2], bb[3], fill[:40], href))
        for ch in el:
            walk(ch, m2, depth + 1)

    walk(root, [1, 0, 0, 1, 0, 0], 0)
    sel = []
    for y, x, tag, w, h, fill, href in rows:
        if w * h < mina:
            continue
        if reg and not (x + w > reg[0] and x < reg[2] and y + h > reg[1] and y < reg[3]):
            continue
        sel.append((y, x, tag, w, h, fill, href))
    sel.sort()
    for y, x, tag, w, h, fill, href in sel:
        print('x%7.1f y%7.1f  %-6s %6.1f x %6.1f  %-22s %s' % (x, y, tag, w, h, fill, href))
    print('共 %d 个' % len(sel))


main()
