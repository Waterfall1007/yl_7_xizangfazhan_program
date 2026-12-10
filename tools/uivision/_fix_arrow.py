# -*- coding: utf-8 -*-
r"""井巷列表行的展开/收缩箭头：对齐 安全看板 的做法（ArrowButton 缩放 1、自身 Image 透明、子节点 chevron 显示箭头）。

安全看板.prefab 里的做法：
  ArrowButton  scale=1  size=51.9x32.1  Image(btn_17_1) alpha=0
  └ chevron    scale=1  size=20x10  pos=(-4.5,0)  sprite=井巷箭头_下.png
  JinghangList.cs 的 LateUpdate 里找 "ContentPanel/ArrowButton/chevron"，点一下 DOLocalRotate(0 / -90, 0.25s)。

视频panel.prefab 现状（问题所在）：
  ArrowButton  scale=0.36  size=55.3x32  Image alpha=0
  └ 箭头        scale=1  size=18.9x9.4  pos=(0,-0.7)  sprite=井巷箭头_下.png
  → 子节点继承 0.36 缩放，实际只渲染 6.8x3.4；且名字不叫 chevron，动画监听根本没挂上。
"""
import io
import re
import time

P = r'Assets\UIPerfabs\视频panel.prefab'

ARROW_RT = '8557736150012820209'
CHEV_RT = '5470551197798626330'
CHEV_GO = '9125268917272028395'


def write_with_retry(path, text):
    for i in range(20):
        try:
            with io.open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
            return True
        except Exception as e:
            print('   retry %d: %s' % (i, e))
            time.sleep(0.3)
    return False


s = io.open(P, encoding='utf-8', newline='').read().replace('\r\n', '\n')
lines = s.split('\n')


def doc_range(fid):
    for i, ln in enumerate(lines):
        if ln.strip().startswith('--- ') and ln.strip().endswith('&' + fid):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('--- '):
                j += 1
            return i, j
    return None


def set_field(fid, name, value, indent):
    rng = doc_range(fid)
    assert rng, '没找到文档 %s' % fid
    i, j = rng
    for k in range(i, j):
        if lines[k].strip().startswith(name + ':'):
            old = lines[k]
            lines[k] = ' ' * indent + name + ': ' + value
            print('   %s  %s -> %s' % (fid, old.strip(), lines[k].strip()))
            return True
    print('   !! %s 里没有 %s' % (fid, name))
    return False


print('1) ArrowButton 缩放 0.36 -> 1')
set_field(ARROW_RT, 'm_LocalScale', '{x: 1, y: 1, z: 1}', 2)

print('2) 箭头尺寸 18.9x9.4 -> 20x10')
set_field(CHEV_RT, 'm_SizeDelta', '{x: 20, y: 10}', 2)

print('3) 箭头节点改名 -> chevron')
rng = doc_range(CHEV_GO)
i, j = rng
done = False
for k in range(i, j):
    if lines[k].strip().startswith('m_Name:'):
        lines[k] = '  m_Name: chevron'
        done = True
        print('   GO %s m_Name -> chevron' % CHEV_GO)
        break
assert done, '没找到 m_Name'

text = '\n'.join(lines)
print('写回:', write_with_retry(P, text))
