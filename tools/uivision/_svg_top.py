# -*- coding: utf-8 -*-
"""Elements in the stats module's icon row and header, incl. <use>."""
import html
import io
import re
import xml.etree.ElementTree as ET

P = r'tools\uivision\out\安全集成平台-环境监测-设备列表.svg'
raw = io.open(P, encoding='utf-8').read()
raw = re.sub(r'xlink:href="data:[^"]*"', 'xlink:href="DATA"', raw)
root = ET.fromstring(raw)
NS = '{http://www.w3.org/2000/svg}'
OX, OY = 29.5, 638.5


def fix(s):
    if not s:
        return ''
    s = html.unescape(s)
    try:
        return s.encode('latin-1').decode('utf-8')
    except Exception:
        return s


def nums(d):
    return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?', d or '')]


def bbox(node):
    tag = node.tag.replace(NS, '')
    if tag == 'rect':
        x, y = float(node.get('x') or 0), float(node.get('y') or 0)
        return x, y, x + float(node.get('width') or 0), y + float(node.get('height') or 0)
    if tag == 'ellipse':
        cx, cy = float(node.get('cx') or 0), float(node.get('cy') or 0)
        rx, ry = float(node.get('rx') or 0), float(node.get('ry') or 0)
        return cx - rx, cy - ry, cx + rx, cy + ry
    if tag == 'use':
        x, y = float(node.get('x') or 0), float(node.get('y') or 0)
        w, h = float(node.get('width') or 0), float(node.get('height') or 0)
        if w and h:
            return x, y, x + w, y + h
        return None
    if tag == 'path':
        v = nums(node.get('d'))
        if len(v) < 4:
            return None
        xs, ys = v[0::2], v[1::2]
        return min(xs), min(ys), max(xs), max(ys)
    return None


rows = []


def walk(node, path):
    name = fix(node.get('id'))
    tag = node.tag.replace(NS, '')
    b = bbox(node)
    if b:
        lx0, ly0 = b[0] - OX, b[1] - OY
        lx1, ly1 = b[2] - OX, b[3] - OY
        if -5 <= lx0 <= 420 and -5 <= ly0 <= 130 and (lx1 - lx0) > 2 and (ly1 - ly0) > 2:
            rows.append((ly0, tag, name, lx0, lx1, ly0, ly1, path[-1] if path else ''))
    for ch in node:
        walk(ch, path + [name])


walk(root, [])
rows.sort()
print('%-6s %-28s %-24s %s' % ('tag', 'id', 'parent', 'local geometry'))
for _, tag, name, x0, x1, y0, y1, parent in rows:
    print('%-6s %-28s %-24s x %+.1f..%+.1f w=%.1f  y %+.1f..%+.1f h=%.1f' % (
        tag, name[:28], parent[:24], x0, x1, x1 - x0, y0, y1, y1 - y0))
