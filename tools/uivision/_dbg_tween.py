import sys, re
sys.path.insert(0,'tools/uivision')
from prefab_tree import parse, build
for path in ['Assets/UIPerfabs/首页perfab.prefab','Assets/UIPerfabs/矿体panel.prefab']:
    print('==', path)
    docs,_=parse(path); gos,trs=build(docs)
    for fid,(cls,body) in docs.items():
        if cls!='114': continue
        if 'isSpeedBased' not in body: continue
        go=re.search(r'm_GameObject: \{fileID: (-?\d+)\}',body)
        gname=gos.get(go.group(1),{}).get('name') if go else '?'
        tg=re.search(r'target: \{fileID: (-?\d+)\}',body)
        tgname=''
        if tg and tg.group(1)!='0':
            t=trs.get(tg.group(1))
            if t: tgname=gos.get(t['go'],{}).get('name')
        anim=re.search(r'animationType: (\d+)',body).group(1)
        tt=re.search(r'targetType: (\d+)',body).group(1)
        ev=re.search(r'endValueV3: \{x: ([^}]+)\}',body).group(1)
        rel=re.search(r'isRelative: (\d)',body).group(1)
        ut=re.search(r'useTargetAsV3: (\d)',body).group(1)
        # current anchoredPosition of owner go
        own=gos.get(go.group(1),{}).get('tr')
        ap=trs[own]['pos'] if own in trs else None
        print(f'  GO={gname!r} own=({ap}) target={tgname!r} animType={anim} targetType={tt} endV3={ev} rel={rel} useTargetAsV3={ut}')
