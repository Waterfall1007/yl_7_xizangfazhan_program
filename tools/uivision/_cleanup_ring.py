# -*- coding: utf-8 -*-
r"""收尾：清掉静态环贴图节点 + 假数据，恢复脚本的数据获取逻辑。

1) Assets\Scripts\UIPanel\anquanjichengpingtai\shipin_shebeizhuangtaitongji.cs
   Start() 恢复成 ringChart.ClearData() + StartCoroutine(RefushData())
2) Assets\UIPerfabs\视频panel.prefab
   - 静态环节点 Left/bg/设备状态统计/环 -> inactive（贴图与节点保留，方便回退）
   - RingChart 节点 -> 重新 active
   - 环的 serie m_Data 清空（去掉 普通摄像头=81 / 智能摄像头=0 / 其他=0 三条假数据）
"""
import io
import re
import time

CS = r'Assets\Scripts\UIPanel\anquanjichengpingtai\shipin_shebeizhuangtaitongji.cs'
PREFAB = r'Assets\UIPerfabs\视频panel.prefab'
RINGCHART_GUID = '7049871747234740403'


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


# ---------- 1) 恢复脚本 ----------
raw = io.open(CS, encoding='utf-8', newline='').read()
print('脚本换行: CRLF=%d  LF-only=%d' % (raw.count('\r\n'), raw.count('\n') - raw.count('\r\n')))
nl = '\r\n' if raw.count('\r\n') > 0 else '\n'
old_block = nl.join([
    '        // ==== TEMP: 先看预制体里的假数据效果，看完恢复 ====',
    '        // ringChart.ClearData();',
    '        // StartCoroutine(RefushData());',
    '        // ==== TEMP END ====',
    ''])
new_block = nl.join([
    '        ringChart.ClearData();',
    '        StartCoroutine(RefushData());',
    ''])
if old_block in raw:
    raw2 = raw.replace(old_block, new_block)
    print('脚本: 命中 TEMP 块 -> 恢复')
elif '// ringChart.ClearData();' not in raw:
    raw2 = raw
    print('脚本: 已经是恢复状态，跳过')
else:
    lines = raw.split(nl)
    out = []
    for ln in lines:
        st = ln.strip()
        if st.startswith('// ==== TEMP'):
            continue
        if st in ('// ringChart.ClearData();', '// StartCoroutine(RefushData());'):
            out.append(ln.replace('// ', '', 1))
            continue
        out.append(ln)
    raw2 = nl.join(out)
    print('脚本: 兜底逐行恢复')
if raw2 != raw:
    print('脚本写回:', write_with_retry(CS, raw2))
else:
    print('脚本未改动')

# ---------- 2) prefab ----------
s = io.open(PREFAB, encoding='utf-8', newline='').read()
s = s.replace('\r\n', '\n')
lines = s.split('\n')


def set_active(lines, go_fid, value):
    for i, ln in enumerate(lines):
        if ln.strip() == '--- !u!1 &%s' % go_fid:
            for j in range(i + 1, min(i + 60, len(lines))):
                if lines[j].startswith('  m_IsActive:'):
                    old = lines[j]
                    lines[j] = '  m_IsActive: %d' % value
                    return old.strip() + ' -> %d' % value
    return 'not found'


def find_go(lines, want_name):
    for i, ln in enumerate(lines):
        m = re.match(r'--- !u!1 &(\d+)$', ln.strip())
        if not m:
            continue
        for j in range(i + 1, min(i + 60, len(lines))):
            if lines[j].startswith('  m_Name:'):
                nm = lines[j].split(':', 1)[1].strip().strip('"')
                if nm == want_name:
                    return m.group(1)
                break
    return None


ring_go = find_go(lines, '\\u73AF')
chart_go = find_go(lines, 'RingChart')
print('环 GO =', ring_go, '| RingChart GO =', chart_go)
if ring_go:
    print('环:', set_active(lines, ring_go, 0))
if chart_go:
    print('RingChart:', set_active(lines, chart_go, 1))

text = '\n'.join(lines)
idx = text.find(RINGCHART_GUID)
assert idx > 0, '没找到 RingChart 组件'
m = re.search(r'\n      m_Data:\n', text[idx:])
if not m:
    print('serie m_Data 未找到或已是 []，跳过')
else:
    start = idx + m.start()
    body_start = start + len('\n      m_Data:\n')
    rest = text[body_start:]
    offs = rest.split('\n')
    n = 0
    while n < len(offs):
        ln = offs[n]
        if ln.startswith('        ') or ln.startswith('      - '):
            n += 1
            continue
        break
    removed = '\n'.join(offs[:n])
    keep = '\n'.join(offs[n:])
    print('serie m_Data 清空: 去掉 %d 行' % n)
    text = text[:start] + '\n      m_Data: []\n' + keep

print('prefab 写回:', write_with_retry(PREFAB, text))
