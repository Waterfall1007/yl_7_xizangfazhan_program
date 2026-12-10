# -*- coding: utf-8 -*-
"""List every SVG element inside the stats module area with decoded names."""
import html
import io
import re
import xml.etree.ElementTree as ET

P = r'tools\uivision\out\安全集成平台-环境监测-设备列表.svg'
raw = io.open(P, encoding='utf-8').read()
raw = re.sub(r'xlink:href="data:[^"]*"', 'xlink:href="DATA"', raw)
root = ET.fromstring(raw)
NS = '{http://www.w3.org/2000/svg}'
MX0, MY0, MX1, MY1 = 20.0, 630.0, 445.0, 1160.0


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
    if tag == 'line':
        xs = [float(node.get('x1') or 0), float(node.get('x2') or 0)]
        ys = [float(node.get('y1') or 0), float(node.get('y2') or 0)]
        return min(xs), min(ys), max(xs), max(ys)
    if tag == 'path':
        v = nums(node.get('d'))
        if len(v) < 4:
            return None
        xs, ys = v[0::2], v[1::2]
        return min(xs), min(ys), max(xs), max(ys)
    return None


rows = []


def walk(node, path, depth):
    name = fix(node.get('id'))
    tag = node.tag.replace(NS, '')
    b = bbox(node)
    if b and tag in ('rect', 'ellipse', 'path', 'line'):
        w, h = b[2] - b[0], b[3] - b[1]
        if MX0 <= b[0] <= MX1 and MY0 <= b[1] <= MY1 and 3 < w < 500 and 3 < h < 600:
            rows.append((w * h, tag, name, b, path[-1] if path else ''))
    for ch in node:
        walk(ch, path + [name], depth + 1)


walk(root, [], 0)
rows.sort(reverse=True)
print('%-6s %-30s %-26s %s' % ('tag', 'id', 'parent', 'geometry (local to module 29.5,638.5)'))
for area, tag, name, b, parent in rows[:45]:
    print('%-6s %-30s %-26s x %+.1f..%+.1f w=%.1f  y %+.1f..%+.1f h=%.1f' % (
        tag, name[:30], parent[:26], b[0] - 29.5, b[2] - 29.5, b[2] - b[0],
        b[1] - 638.5, b[3] - 638.5, b[3] - b[1]))
