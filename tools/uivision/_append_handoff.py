# -*- coding: utf-8 -*-
r"""在 HANDOFF.md 末尾追加本轮（2026-12-08 下午）的结论与教训。"""
import io
import time

P = r'tools\uivision\HANDOFF.md'

add = """

## 十、视频监控页收尾（2026-12-08 下午）：localScale 才是尺寸问题的根因

### 1) 两处 localScale（这次终于对上了设计稿）
- `Left/bg/设备状态统计/Image (1)/接入总数` 的 RectTransform 是 **`m_LocalScale: 0.5`** → 里面的六边形底图（`接入总数.png` 158×171）和三个文字全被缩到一半，实测只有 76×84，用户反馈「接入总数小了很多」就是它。改成 `{x: 1, y: 1, z: 1}` 后按设计尺寸渲染。
- `Right/bg (1)/视频墙/videos/videoitem`（4 个）的 RectTransform 是 **`m_LocalScale: 2`**，而 `安全看板.prefab` 里是 1 → 377×213 的块被放大成 754×426，四块互相压住并溢出框体，这就是「视频墙尺寸很离谱、超出框体」的真因。改成 1 后正常。
- **教训：`sync_subtree.py` 只同步锚点/位置/尺寸/组件字段，不同步 `m_LocalScale`。** 跨 prefab 复刻后必须单独核对缩放，否则「样式完全复刻」做不到。排查任何「尺寸不对/比设计稿小一半或大一倍」的问题，第一步先看 `m_LocalScale`，别急着量锚点。
- 一次性列出所有非 1 缩放的脚本：`tools/uivision/_set_scale.py`（顺带打印每个非 1 缩放的 RectTransform 属于哪个 GO）。

### 2) 饼图（XCharts 环）最终结论
- 配置全部正确仍不绘制：serie `m_Type: 8`(Ring)、`m_Center [0.5,0.5]`、`m_Radius [69.25, 84.75]`（绝对像素）、数据单段 81、`m_Show: 1`、`RingChart`/`painter_0` 都 active、`DrawSerieRing.DrawSerie` 的入口条件也满足 → 一个像素都不画。**结论：这个工程里的 XCharts 环离线改配置改不出来，别再耗时间。**
- 替代方案（已实现并验证可见）：从设计稿 @2x 直接抠环 → `Assets\\UI\\安全集成平台_slices\\环-普通摄像头.png`（340×340，几何遮罩只保留环带：外径 169.5 / 内径 138.5），放在 `Left/bg/设备状态统计/环`，(238, 842.25) 170×170。生成脚本 `_gen_ring.py`。
- 设计稿的环**顶部本来就有缺口**（中列扫过，顶部 40 行无蓝色像素），贴图忠实还原了它，不是 bug。
- 用户确认尺寸对之后要求**清除静态环 + 假数据、恢复数据获取**：`_cleanup_ring.py` 做三件事 —— ① `环` 节点 `m_IsActive: 0`（节点与贴图保留，方便回退）；② `RingChart` 节点恢复 active；③ 环的 serie `m_Data` 清空成 `[]`（原来那 3 条 `普通摄像头=81 / 智能摄像头=0 / 其他=0` 已删，共 612 行）；④ `shipin_shebeizhuangtaitongji.cs` 的 `Start()` 恢复成 `ringChart.ClearData(); StartCoroutine(RefushData());`。
- 现在这个面板是「RingChart 接真实数据」的状态。**如果运行时环还是不显示，就说明 XCharts 环在本工程里确实不工作，把 `环` 节点重新 active 即可立刻看到设计稿效果**（或者以后改成代码画环）。

### 3) 其它本轮踩坑
- 写 prefab/scene 一律 `encoding='utf-8'`、`newline=''`、**不带 BOM**；带 BOM 会让 `check_prefab.py` 报「文件不是以 %YAML 开头」。
- 用 CLI 给 `clone_node.py --name` 传中文时，写进 prefab 的 `m_Name` 可能是**未转义的原始 UTF-8**（其它地方都是 `\\uXXXX`）。用 `[System.IO.File]` 或 python 检查「非 ASCII 字节数」，非 0 就改成转义形式。
- `apply_rect.py --set/--active` 只认**名字路径**（如 `Left/bg/设备状态统计/环`），传 fileID 会报 `0 matches`。
- 读 .cs 判断换行必须用 `io.open(..., newline='')`，否则 CRLF 被统一成 LF，按 `\\r\\n` 拼的替换串永远匹配不上（这次因此走了兜底分支）。
- PowerShell 里 `python -c "..."` 打印含 `✓` 等字符会 `UnicodeEncodeError: 'gbk' codec`（控制台编码），要么设 `PYTHONIOENCODING=utf-8`，要么改用 `read` 工具看文件。
"""

s = io.open(P, encoding='utf-8', newline='').read()
if '## 十、视频监控页收尾' in s:
    print('已存在第十节，跳过')
else:
    nl = '\r\n' if s.count('\r\n') > 0 else '\n'
    body = add if nl == '\n' else add.replace('\n', nl)
    for i in range(20):
        try:
            with io.open(P, 'w', encoding='utf-8', newline='') as f:
                f.write(s + body)
            print('已追加，文件行数 =', (s + body).count(nl) + 1)
            break
        except Exception as e:
            print('retry', i, e)
            time.sleep(0.3)
