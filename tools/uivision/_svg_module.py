# -*- coding: utf-8 -*-
"""Dump decoded SVG subtree geometry for the stats module."""
import html
import io
import re
import xml.etree.ElementTree as ET

P = r'tools\uivision\out\安全集成平台-环境监测-设备列表.svg'
raw = io.open(P, encoding='utf-8').read()
raw = re.sub(r'xlink:href="data:[^"]*"', 'xlink:href="DATA"', raw)
root = ET.fromstring(raw)
NS = '{http://www.w3.org/2000/svg}'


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
    if tag == 'circle':
        cx, cy, r = float(node.get('cx') or 0), float(node.get('cy') or 0), float(node.get('r') or 0)
        return cx - r, cy - r, cx + r, cy + r
    if tag == 'line':
        xs = [float(node.get('x1') or 0), float(node.get('x2') or 0)]
        ys = [float(node.get('y1') or 0), float(node.get('y2') or 0)]
        return min(xs), min(ys), max(xs), max(ys)
    if tag == 'path':
        v = nums(node.get('d'))
        xs, ys = v[0::2], v[1::2]
        if not xs:
            return None
        return min(xs), min(ys), max(xs), max(ys)
    if tag == 'use':
        return None
    return None


TARGET = '实时状态统计'
hits = []


def walk(node, path):
    name = fix(node.get('id'))
    if TARGET in name:
        hits.append((node, path + [name]))
    for ch in node:
        walk(ch, path + [name])


walk(root, [])
print('groups matching', TARGET, len(hits))
if hits:
    node, path = hits[0]
    print('path:', ' > '.join(path))
    print('children:')
    for ch in node:
        tag = ch.tag.replace(NS, '')
        b = bbox(ch)
        nm = fix(ch.get('id')) or tag
        print('  %-6s %-34s %s' % (tag, nm[:34],
                                   'x %.1f..%.1f (w %.1f) y %.1f..%.1f (h %.1f)' % (
                                       b[0], b[2], b[2] - b[0], b[1], b[3], b[3] - b[1])
                                   if b else ''))
