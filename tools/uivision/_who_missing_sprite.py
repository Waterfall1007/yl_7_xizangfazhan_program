import io, os, re, sys
ROOT = os.getcwd()
raw = io.open(sys.argv[1], encoding='utf-8', errors='replace').read()
names = {}
for m in re.finditer(r'^--- !u!1 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', raw, re.M):
    nm = re.search(r'm_Name: (.*)', m.group(2))
    if nm:
        names[m.group(1)] = nm.group(1) if False else nm.group(1)
        names[m.group(1)] = nm.group(1)
for m in re.finditer(r'^--- !u!1 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', raw, re.M):
    nm = re.search(r'm_Name: (.*)', m.group(2))
    if nm:
        names[m.group(1)] = nm.group(1)
# name lookup by GameObject fileID: read m_Name line
nmap = {}
for m in re.finditer(r'^--- !u!1 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', raw, re.M):
    nm = re.search(r'm_Name: (.*)', m.group(2))
    if nm:
        nmap[m.group(1)] = nm.group(1)
HAVE = set()
for dirpath, _d, files in os.walk(os.path.join(ROOT, 'Assets')):
    for f in files:
        if f.endswith('.meta'):
            try:
                head = io.open(os.path.join(dirpath, f), encoding='utf-8', errors='replace').read(200)
            except Exception:
                continue
            mm = re.search(r'^guid: ([0-9a-f]{32})', head, re.M)
            if mm: HAVE.add(mm.group(1))
hits = {}
for m in re.finditer(r'^--- !u!114 &(\d+)\n((?:.*\n)*?)(?=^--- |\Z)', raw, re.M):
    body = m.group(2)
    if 'm_Sprite:' not in body: continue
    sp = re.search(r'm_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]{32}), type: (\d+)\}', body)
    if not sp: continue
    guid = sp.group(2)
    if guid in HAVE or guid == '0000000000000000f000000000000000': continue
    g = re.search(r'm_GameObject: \{fileID: (\d+)\}', body)
    gofid = g.group(1) if g else '?'
    hits.setdefault(guid, []).append(gofid)
# resolve names: GameObject fid -> transform -> parent name is inside GO block; simplest: search GO block for m_Name
def go_name(fid):
    m = re.search(r'^--- !u!1 &' + fid + r'\n((?:.*\n)*?)(?=^--- |\Z)', raw, re.M)
    if not m: return '?'
    nm = re.search(r'm_Name: (.*)', m.group(1))
    return nm.group(0).strip() if nm else '?'
for guid, gos in hits.items():
    print(guid, '->', ', '.join(go_name(x) for x in gos))
