# -*- coding: utf-8 -*-
import io, re, sys, time

p = r'Assets\UIPerfabs\视频panel.prefab'
TARGET = '6882171491470933142'
s = io.open(p, encoding='utf-8').read()

# 1) 找出所有 localScale 不是 1 的 RectTransform，并标注属于哪个 GO
docs = re.split(r'(?m)^(?=--- !u!)', s)
names = {}
for d in docs:
    m = re.match(r'--- !u!1 &(\d+)', d)
    if m:
        nm = re.search(r'(?m)^  m_Name: (.*)$', d)
        names[m.group(1)] = (nm.group(1) if nm else '').strip()

report = []
for d in docs:
    m = re.match(r'--- !u!224 &(\d+)', d)
    if not m:
        continue
    sc = re.search(r'(?m)^  m_LocalScale: \{x: ([-\d.e]+), y: ([-\d.e]+), z: ([-\d.e]+)\}', d)
    if not sc:
        continue
    if abs(float(sc.group(1)) - 1) > 1e-4 or abs(float(sc.group(2)) - 1) > 1e-4:
        go = re.search(r'(?m)^  m_GameObject: \{fileID: (\d+)\}', d)
        report.append((m.group(1), names.get(go.group(1), '?') if go else '?', sc.group(1), sc.group(2)))
print('非 1 缩放的 RectTransform:')
for r in report:
    print('   RT %s  GO=%s  scale=(%s, %s)' % r)

# 2) 把目标节点缩放改成 1
cnt = 0
out = []
for d in docs:
    m = re.match(r'--- !u!224 &(\d+)', d)
    if m and m.group(1) == TARGET:
        d2, n = re.subn(r'(?m)^  m_LocalScale: \{[^}]*\}', '  m_LocalScale: {x: 1, y: 1, z: 1}', d)
        if n:
            cnt += 1
            d = d2
    out.append(d)
s2 = ''.join(out)
print('目标 RT %s 缩放改为 1 的文档数: %d' % (TARGET, cnt))
for i in range(20):
    try:
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(s2)
        print('written'); break
    except Exception as e:
        print('retry', i, e); time.sleep(0.3)
