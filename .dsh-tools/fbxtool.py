import struct, zlib, os, sys, io, json

class Node:
    __slots__ = ("name", "props", "children")
    def __init__(self, name, props):
        self.name = name; self.props = props; self.children = []

def read_props(data, pos, n):
    props = []
    for _ in range(n):
        t = data[pos:pos+1]; pos += 1
        if t == b'Y': v = struct.unpack_from('<h', data, pos)[0]; pos += 2
        elif t == b'C': v = data[pos] != 0; pos += 1
        elif t == b'I': v = struct.unpack_from('<i', data, pos)[0]; pos += 4
        elif t == b'F': v = struct.unpack_from('<f', data, pos)[0]; pos += 4
        elif t == b'D': v = struct.unpack_from('<d', data, pos)[0]; pos += 8
        elif t == b'L': v = struct.unpack_from('<q', data, pos)[0]; pos += 8
        elif t in b'fdlib':
            alen, enc, clen = struct.unpack_from('<III', data, pos); pos += 12
            raw = data[pos:pos+clen]; pos += clen
            if enc == 1: raw = zlib.decompress(raw)
            fmt = {b'f':'f', b'd':'d', b'l':'q', b'i':'i', b'b':'?'}[t]
            sz = {'f':4,'d':8,'l':8,'i':4,'b':1}[fmt]
            v = list(struct.unpack_from('<%d%s' % (alen, fmt), raw, 0)) if alen and sz*alen <= len(raw) else []
        elif t in (b'S', b'R'):
            ln = struct.unpack_from('<I', data, pos)[0]; pos += 4
            v = data[pos:pos+ln]; pos += ln
        else: raise ValueError(f"unknown prop type {t!r}")
        props.append(v)
    return props, pos

def read_node(data, pos, version):
    if version >= 7500:
        end, nprops, plen = struct.unpack_from('<QQQ', data, pos); pos += 24
        nlen = data[pos]; pos += 1
    else:
        end, nprops, plen = struct.unpack_from('<III', data, pos); pos += 12
        nlen = data[pos]; pos += 1
    if end == 0: return None, pos
    name = data[pos:pos+nlen].decode('utf-8', 'replace'); pos += nlen
    props, pos = read_props(data, pos, nprops)
    node = Node(name, props)
    while pos < end:
        child, pos = read_node(data, pos, version)
        if child is None: break
        node.children.append(child)
    return node, end

def parse(path):
    data = open(path, 'rb').read()
    version = struct.unpack_from('<I', data, 23)[0]
    root = Node('ROOT', [])
    pos = 27
    while pos < len(data) - 200:
        node, newpos = read_node(data, pos, version)
        if node is None: break
        root.children.append(node)
        if newpos <= pos: break
        pos = newpos
    return root, version

def walk(n, out=None):
    out = out if out is not None else []
    out.append(n)
    for c in n.children: walk(c, out)
    return out

def dec(v):
    if not isinstance(v, bytes): return v
    for enc in ('utf-8', 'gbk', 'latin-1'):
        try: return v.decode(enc)
        except UnicodeDecodeError: pass
    return repr(v)

def p70(n):
    d = {}
    for x in walk(n):
        if x.name == 'P' and len(x.props) >= 2 and isinstance(x.props[0], bytes):
            d[dec(x.props[0])] = x.props[-1]
    return d

def arr(node, name):
    for c in node.children:
        if c.name == name and c.props and isinstance(c.props[0], list):
            return c.props[0]
    return []

def model_matrix(props):
    """return (t, s) from Lcl Translation / Lcl Scaling / Lcl Rotation (deg XYZ)."""
    t = props.get('Lcl Translation', [0.0, 0.0, 0.0])
    s = props.get('Lcl Scaling', [1.0, 1.0, 1.0])
    r = props.get('Lcl Rotation', [0.0, 0.0, 0.0])
    if isinstance(t, (int, float)): t = [t, 0, 0]
    if isinstance(s, (int, float)): s = [s, s, s]
    if isinstance(r, (int, float)): r = [r, 0, 0]
    return list(t), list(s), list(r)

def rot_apply(r, v):
    import math
    rx, ry, rz = [math.radians(a) for a in r]
    x, y, z = v
    # X
    y, z = y*math.cos(rx) - z*math.sin(rx), y*math.sin(rx) + z*math.cos(rx)
    # Y
    x, z = x*math.cos(ry) + z*math.sin(ry), -x*math.sin(ry) + z*math.cos(ry)
    # Z
    x, y = x*math.cos(rz) - y*math.sin(rz), x*math.sin(rz) + y*math.cos(rz)
    return [x, y, z]

def bbox(path, apply_node=True):
    root, ver = parse(path)
    flat = walk(root)
    gs = {}
    for n in flat:
        if n.name == 'GlobalSettings':
            gs = p70(n); break
    objs = [n for n in flat if n.name == 'Objects']
    objs = objs[0] if objs else Node('empty', [])
    models = {dec(m.props[1]).split('\x00')[0]: m for m in objs.children if m.name == 'Model'}
    lo = [1e30]*3; hi = [-1e30]*3
    counts = []
    for g in objs.children:
        if g.name != 'Geometry': continue
        verts = arr(g, 'Vertices')
        if not verts: continue
        counts.append(len(verts)//3)
        # find model whose geometry name matches
        gname = dec(g.props[1]).split('\x00')[0]
        m = models.get(gname)
        t, s, r = model_matrix(p70(m)) if (m and apply_node) else ([0,0,0], [1,1,1], [0,0,0])
        for i in range(0, len(verts), 3):
            v = [verts[i]*s[0], verts[i+1]*s[1], verts[i+2]*s[2]]
            if r != [0,0,0]: v = rot_apply(r, v)
            for k in range(3):
                c = v[k] + t[k]
                if c < lo[k]: lo[k] = c
                if c > hi[k]: hi[k] = c
    return dict(up=gs.get('UpAxis'), unit=gs.get('UnitScaleFactor'), lo=lo, hi=hi,
                verts=sum(counts), meshes=len(counts))

def meta_scale(meta_path):
    if not os.path.exists(meta_path): return 1.0, True
    txt = open(meta_path, encoding='utf-8', errors='replace').read()
    import re
    g = re.search(r'\n  globalScale: ([-\d.eE]+)', txt)
    u = re.search(r'useFileUnits: (\d)', txt)
    return (float(g.group(1)) if g else 1.0), (u.group(1) == '1' if u else True)

def unity_bbox(path, verbose=False):
    """bbox converted to Unity world axes/units (Z-up fbx -> Y-up unity)."""
    b = bbox(path)
    gs, use_units = meta_scale(path + '.meta')
    unit = b['unit'] or 100.0
    s = (unit / 100.0) * gs if use_units else gs
    lo = [c*s for c in b['lo']]; hi = [c*s for c in b['hi']]
    up = b['up']
    if up == 2:      # Z-up -> Unity Y-up: (x, y, z) -> (x, z, -y)
        lo2 = [lo[0], lo[2], -hi[1]]
        hi2 = [hi[0], hi[2], -lo[1]]
        lo, hi = lo2, hi2
    return lo, hi, b, s
