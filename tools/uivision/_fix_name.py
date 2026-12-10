import io, time
p = r'Assets\UIPerfabs\视频panel.prefab'
s = io.open(p, encoding='utf-8').read()
before = s.count('m_Name: 环')
s2 = s.replace('m_Name: 环', 'm_Name: "\\u73AF"')
print('replaced', before)
for i in range(20):
    try:
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(s2)
        print('written'); break
    except Exception as e:
        print('retry', i, e); time.sleep(0.3)
