# -*- coding: utf-8 -*-
"""Dump the design SVG's stats-module subtree: group names, transforms, image sizes."""
import html
import io
import re
import xml.etree.ElementTree as ET

P = r'tools\uivision\out\安全集成平台-环境监测-设备列表.svg'
raw = io.open(P, encoding='utf-8').read()
raw = re.sub(r'xlink:href="data:[^"]*"', 'xlink:href="DATA"', raw)
root = ET.fromstring(raw)
NS = '{http://www.w3.org/2000/svg}'

# module area at 1x
MX0, MY0, MX1, MY1 = 29.5, 638.5, 431.5, 1145.0


def parse_tr(t):
    m = re.match(r'translate\(([-\d.]+)[ ,]([-\d.]+)\)', t or '')
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)


def walk(node, ox, oy, path):
    tr = node.get('transform')
    if tr:
        dx, dy = parse_tr(tr)
        ox, oy = ox + dx, oy + dy
    tag = node.tag.replace(NS, '')
    name = html.unescape(node.get('id') or tag)
    if tag == 'image':
        x = float(node.get('x') or 0) + ox
        y = float(node.get('y') or 0) + oy
        w = float(node.get('width') or 0)
        h = float(node.get('height') or 0)
        if MX0 - 5 <= x <= MX1 and MY0 - 5 <= y <= MY1:
            print('  IMAGE  x=%.1f y=%.1f w=%.1f h=%.1f   local(%+.1f,%+.1f)  parent=%s' % (
                x, y, w, h, x - MX0, y - MY0, path[-2] if len(path) > 1 else path[-1]))
    if tag == 'rect':
        x = float(node.get('x') or 0) + ox
        y = float(node.get('y') or 0) + oy
        w = float(node.get('width') or 0)
        h = float(node.get('height') or 0)
        if MX0 - 5 <= x <= MX1 and MY0 - 5 <= y <= MY1 and w < 700 and h < 700:
            print('  RECT   x=%.1f y=%.1f w=%.1f h=%.1f   local(%+.1f,%+.1f)  parent=%s' % (
                x, y, w, h, x - MX0, y - MY0, path[-2] if len(path) > 1 else path[-1]))
    for ch in node:
        walk(ch, ox, oy, path + [name])


walk(root, 0, 0, [])
