# -*- coding: utf-8 -*-
"""Final tab-bar fix for 环境panel.prefab:
1) 设备列表 module + its own tab条_设备 bar -> inactive (so only ONE bar can ever draw).
2) Centre each Changebuttons label on its highlighted half of the 408-wide bar
   (left half centre = 102, right half centre = 306).
3) Touch the file so Unity reimports it.
"""
import re, os, io, time

PATH = r'Assets\UIPerfabs\环境panel.prefab'
raw = io.open(PATH, encoding='utf-8', errors='replace').read()
orig = raw

GO_DEV_MODULE = '6176006452920173093'   # 设备列表 (module root)
GO_DEV_BAR = '6744969455031905794'      # tab条_设备
GO_BTN_JX = '8474127706690539981'       # 井巷工程 button
GO_BTN_SB = '7988863169169937682'       # 设备列表 button
BAR_W, LEFT_C, RIGHT_C = 408.0, 102.0, 306.0

# --- index objects -----------------------------------------------------------
docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
blocks = []          # (cls, id, start_of_header, end)
for i, (s, e) in enumerate(docs):
    end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
    hdr = raw[s:e]
    m = re.match(r'--- !u!(\d+) &(\d+)', hdr)
    blocks.append([m.group(1), m.group(2), s, end])

bmap = {b[1]: b for b in blocks}


def body(bid):
    b = bmap[bid]
    return raw[b[2]:b[3]]


def set_line(bid, pattern, repl, count=1):
    """Replace inside one block only; return new block text."""
    global raw
    b = bmap[bid]
    seg = raw[b[2]:b[3]]
    new, n = re.subn(pattern, repl, seg, count=count)
    if n:
        raw = raw[:b[2]] + new + raw[b[3]:]
        # re-index because lengths changed
        _reindex()
    return n


def _reindex():
    global blocks, bmap, docs
    docs = [(m.start(), m.end()) for m in re.finditer(r'--- !u!\d+ &\d+[^\n]*\n', raw)]
    blocks = []
    for i, (s, e) in enumerate(docs):
        end = docs[i + 1][0] if i + 1 < len(docs) else len(raw)
        m = re.match(r'--- !u!(\d+) &(\d+)', raw[s:e])
        blocks.append([m.group(1), m.group(2), s, end])
    bmap = {b[1]: b for b in blocks}


# --- 1) deactivate module + its bar -----------------------------------------
for gid, label in ((GO_DEV_MODULE, u'设备列表 module'), (GO_DEV_BAR, u'tab条_设备')):
    n = set_line(gid, r'm_IsActive: 1', 'm_IsActive: 0')
    print('%-22s m_IsActive -> %s (%d)' % (label, '0' if n else 'unchanged', n))

# --- 2) centre labels --------------------------------------------------------
tr2go, go2tr = {}, {}
for cls, bid, s, e in blocks:
    if cls in ('4', '224'):
        seg = raw[s:e]
        g = re.search(r'm_GameObject: \{fileID: (\d+)\}', seg)
        if g:
            tr2go[bid] = g.group(1)
            go2tr[g.group(1)] = bid


def children_of(go):
    tr = go2tr[go]
    out = []
    for cls, bid, s, e in blocks:
        if cls in ('4', '224') and ('m_Father: {fileID: %s}' % tr) in raw[s:e]:
            out.append(tr2go.get(bid))
    return [c for c in out if c]


def text_of(go):
    """Return (text_component_id, decoded text) for the Text on this GO, if any."""
    for cls, bid, s, e in blocks:
        if cls == '1' and bid == go:
            seg = raw[s:e]
            for m in re.finditer(r'component: \{fileID: (\d+)\}', seg):
                cid = m.group(1)
                cb = bmap.get(cid)
                if cb and cb[0] == '114' and 'm_FontData' in raw[cb[2]:cb[3]]:
                    t = re.search(r'\n  m_Text: (.*)', raw[cb[2]:cb[3]])
                    return cid, (t.group(1).strip() if t else '')
    return None, None


for btn, target, name in ((GO_BTN_JX, LEFT_C, u'井巷工程'), (GO_BTN_SB, RIGHT_C, u'设备列表')):
    # button rect -> centre offset
    seg = raw[bmap[go2tr[btn]][2]:bmap[go2tr[btn]][3]]
    ap = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', seg)
    btn_x = float(ap.group(1))
    want = target - btn_x
    found = False
    for ch in children_of(btn):
        cid, txt = text_of(ch)
        if cid:
            cseg = raw[bmap[cid][2]:bmap[cid][3]]
            m = re.search(r'm_AnchoredPosition: \{x: ([-\d.]+), y: ([-\d.]+)\}', cseg)
            if not m:
                continue
            cur = float(m.group(1))
            set_line(cid, r'(m_AnchoredPosition: \{x: )[-0-9.]+',
                     r'\g<1>%.2f' % want)
            print('%-10s label x %.2f -> %.2f  (button %.2f, target centre %.0f)'
                  % (name, cur, want, btn_x, target))
            found = True
    if not found:
        print('!! label not found for', name)

# --- 3) verify ---------------------------------------------------------------
print('--- verify ---')
for gid, label in ((GO_DEV_MODULE, u'设备列表 module'), (GO_DEV_BAR, u'tab条_设备')):
    seg = raw[bmap[gid][2]:bmap[gid][3]]
    m = re.search(r'm_IsActive: (\d)', seg)
    print('%-22s act=%s' % (label, m.group(1) if m else '?'))

io.open(PATH, 'w', encoding='utf-8', newline='').write(raw)
os.utime(PATH, None)
print('written %d bytes (was %d), mtime touched' % (len(raw), len(orig)))
