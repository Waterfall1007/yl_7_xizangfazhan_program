# -*- coding: utf-8 -*-
"""Outline of the design SVG: groups, transforms, images."""
import html
import io
import re
import xml.etree.ElementTree as ET

P = r'tools\uivision\out\安全集成平台-环境监测-设备列表.svg'
raw = io.open(P, encoding='utf-8').read()
raw = re.sub(r'xlink:href="data:[^"]*"', 'xlink:href="DATA"', raw)
root = ET.fromstring(raw)
NS = '{http://www.w3.org/2000/svg}'


def parse_tr(t):
    if not t:
        return 0.0, 0.0
    m = re.match(r'translate\(([-\d.]+)[ ,]([-\d.]+)\)', t)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.match(r'matrix\(([-\d.]+)[ ,]([-\d.]+)[ ,]([-\d.]+)[ ,]([-\d.]+)[ ,]([-\d.]+)[ ,]([-\d.]+)\)', t)
    if m:
        return float(m.group(5)), float(m.group(6))
    return 0.0, 0.0


imgs = []
counts = {}


def walk(node, ox, oy, depth, path):
    tag = node.tag.replace(NS, '')
    counts[tag] = counts.get(tag, 0) + 1
    dx, dy = parse_tr(node.get('transform'))
    ox, oy = ox + dx, oy + dy
    name = html.unescape(node.get('id') or '')
    if tag == 'image':
        x = float(node.get('x') or 0) + ox
        y = float(node.get('y') or 0) + oy
        imgs.append((x, y, float(node.get('width') or 0), float(node.get('height') or 0),
                     ' > '.join(path[-3:])))
    if tag == 'g' and depth <= 3:
        print('%sG %-46s tr=%s' % ('  ' * depth, name[:46], node.get('transform')))
    for ch in node:
        walk(ch, ox, oy, depth + 1, path + [name])


walk(root, 0, 0, 0, [])
print('counts', counts)
print('images', len(imgs))
for i in imgs[:40]:
    print('  x=%.1f y=%.1f w=%.1f h=%.1f  %s' % i)
