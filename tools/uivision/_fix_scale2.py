# -*- coding: utf-8 -*-
import io, re, time
p = r'Assets\UIPerfabs\视频panel.prefab'
TARGETS = ['6882171493152234917', '6882171492392947071', '6882171493047346659', '6882171491396836088']
s = io.open(p, encoding='utf-8').read()
docs = re.split(r'(?m)^(?=--- !u!)', s)
out = []
cnt = 0
for d in docs:
    m = re.match(r'--- !u!224 &(\d+)', d)
    if m and m.group(1) in TARGETS:
        d, n = re.subn(r'(?m)^  m_LocalScale: \{[^}]*\}', '  m_LocalScale: {x: 1, y: 1, z: 1}', d)
        cnt += n
    out.append(d)
s2 = ''.join(out)
print('videoitem 缩放改成 1 的文档数:', cnt)
for i in range(20):
    try:
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(s2)
        print('written'); break
    except Exception as e:
        print('retry', i, e); time.sleep(0.3)
