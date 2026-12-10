# -*- coding: utf-8 -*-
import sys, re, runpy
sys.path.insert(0, r'tools\uivision')
PREF = r'Assets\UIPerfabs\环境panel.prefab'
TOOL = r'tools\uivision\apply_rect.py'
def ar(args):
    old = sys.argv[:]
    sys.argv = [TOOL] + args
    try: runpy.run_path(TOOL, run_name='__main__')
    except SystemExit: pass
    finally: sys.argv = old
# label + inner frame
ar([PREF, '--set', '6630034513373001681', '--rect', '278.6,128.5,120,30'])
ar([PREF, '--set', '7273207896271607749', '--rect', '39,189.3,392.4,421.5'])
ar([PREF, '--set', '7273207896271607749', '--rect', '39,189.3,392.4,421.5'])
ar([PREF, '--set', '5333722946615801479', '--rect', '39,189.3,392.4,421.5'])
ar([PREF, '--set', '4641178337693151536', '--rect', '39,189.3,392.4,421.5'])
# activation + selected state
raw = open(PREF, encoding='utf-8', errors='replace').read()
parts = re.split(r'(?m)^(?=--- !u!)', raw)
names = {}
for blk in parts:
    if re.match(r'--- !u!1 &', blk):
        m = re.search(r'm_Name: (.*)', blk)
        if m: names[re.search(r'--- !u!1 &(\d+)', blk).group(1)] = m.group(1).strip().strip('"')
act = {'1004356826531810907': '1', '4558556250530731692': '0'}
for i, blk in enumerate(parts):
    if re.match(r'--- !u!1 &', blk):
        fid = re.search(r'--- !u!1 &(\d+)', blk).group(1)
        if fid in act:
            parts[i] = re.sub(r'm_IsActive: \d', 'm_IsActive: ' + act[fid], blk)
sel = {'8474127706690539981': '1', '7988863169169937682': '0'}
for i, blk in enumerate(parts):
    if 'isSelectedState' not in blk: continue
    mg = re.search(r'm_GameObject: \{fileID: (\d+)\}', blk)
    if mg and mg.group(1) in sel:
        parts[i] = re.sub(r'isSelectedState: \d', 'isSelectedState: ' + sel[mg.group(1)], blk)
open(PREF, 'w', encoding='utf-8', newline='').write(''.join(parts))
print('done')
