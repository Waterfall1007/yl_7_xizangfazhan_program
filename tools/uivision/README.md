# uivision — 把界面图变成结构化数据

用途：当前会话的模型（deepseek-v4.1-flash）**没有图像输入能力**，`read_image` 会直接报错。
这套工具用"OCR + 像素统计 + 数值比对"代替看图，把效果图翻译成坐标、颜色、字号、文字，
并把 Unity 实际渲染结果与效果图做数值比对来验收。

工具放在 `tools/` 下而不是 `Assets/` 下，Unity 不会导入、不产生 meta、不影响打包。

## 1. 读文字：ocr_words.ps1

Windows 自带 OCR 引擎（`Windows.Media.Ocr`），支持 `zh-Hans-CN`。

```powershell
# 注意：本机 PowerShell 执行策略禁止直接跑 .ps1，用 scriptblock 加载
$sb = [scriptblock]::Create((Get-Content -Raw '.\tools\uivision\ocr_words.ps1'))
& $sb -ImagePath "效果图.png" -OutJson "tools\uivision\out\ocr.json"
```

输出 JSON：`{ image, width, height, engine, lines:[ {text,x,y,w,h,words:[...]} ] }`，
坐标是图片像素、左上原点。`h` 约等于字号，可直接换算 TMP fontSize。

控制台中文需先设：`[Console]::OutputEncoding=[System.Text.Encoding]::UTF8`

## 2. 读结构：analyze.py

```powershell
python tools/uivision/analyze.py 效果图.png --cols 100 --top 12 --edges
```

- `--top`：主色板（按占比排序，hex + 亮度），用于取背景色/主色调
- 亮度 ASCII 图：粗粒度布局骨架（哪里有面板、哪里是空的）
- `--edges`：接近纯色的整行/整列 → 面板边界、分割线坐标
- `--colors`：逐格 hex 网格，用于精确取色
- `--region x,y,w,h`：只看局部

## 3. 验收：diff.py

改了 prefab 之后，Unity 跑一帧截图，跟效果图做数值比对，**不需要人眼看**。

```powershell
python tools/uivision/diff.py 效果图.png 截图.png --cols 32 --rows 18
```

输出：差异像素占比、平均色差、差异热力图、以及最需要修的矩形区域
（`x/y/w/h` + 效果图该处均色 vs 截图均色）。坐标可直接对应到 RectTransform。

**复核过**：往一张 2256x1110 的底图里注入两块色块（1400,300 红 / 200,800 绿），
工具报出 `x=1350 y=237 w=600 h=474` 和 `x=150 y=790 w=750 h=158`，位置对得上。

## 验收方式（2025-11-26 变更）

**不再用 `首页.png` 做像素比对**（该文件已丢失，且用户确认不再使用）。
参考源改为 **`首页.svg`**，验证方式从"像素 diff"改为 **数值对表**：

1. SVG / OCR 给出目标矩形（`首页.规格-合并.md`）
2. `prefab_layout.py` 给出场景里节点的实际绝对矩形
3. 两边逐个对比，误差写成像素差

几何、圆角、颜色、线宽都能这样验；**画面观感**只能靠人眼确认。

文字内容与坐标仍取自 `首页.ocr.merged.json`（早期从 PNG 提取，已固化，不受影响）。

## 渲染截图与设计坐标的换算

若 Game 视图分辨率 ≠ 3096×1204，截图需按 **宽度** 缩放换算：
`设计坐标 = 截图坐标 × 3096 / 截图宽度`（CanvasScaler 是 match=0 宽度基准）。
实测 2520 宽截图时缩放为 0.8140，标题/BAOWU/tab 三者误差 ≤5px，映射成立。
缺点是 15px 的字缩到 12px，OCR 开始失效，所以精确核对建议把 Game 视图设成 3096×1204。


## 局限（必须知道）

- OCR 只给文字和框，**给不了**：图标形状、渐变方向、阴影、圆角半径、九宫格切法、
  精确的层级遮挡关系、hover/按下态的区别
- 图表（折线/柱状）只能拿到外框和轴标签，拿不到具体曲线走向
- 有 SVG 时圆角 `rx`、描边宽度、渐变色标可用 `svg_spec.py` 精确读取，不必靠猜；
  无 SVG 时只能靠补一句描述，或者靠反复 diff 收敛
- 因此仍建议：能切到支持视觉的模型就用视觉；这套工具是退路，不是等价物

---

# 设计源（Figma 导出的 SVG）

**首页设计源**：`tools/uivision/out/首页.svg`（3096×1204，5.46 MB）
这份是唯一副本，桌面上的原文件已被移走。改版时覆盖它，然后重跑下面两步。

Figma 导出注意：
- 勾 **Include "id" attribute** —— 否则 `id` 全空，面板归属只能靠位置猜
- **不要**勾 Outline text —— 不过这份已经转曲了，文字靠同目录 PNG 的 OCR 补

## 4. 读 SVG：svg_spec.py / svg_paths.py

```powershell
python tools/uivision/svg_spec.py   tools/uivision/out/首页.svg --no-paths
python tools/uivision/svg_paths.py  tools/uivision/out/首页.svg --min-frame 150 --show frames
```

`svg_spec.py` 读 `rect`/`circle`/`line`/`text`/`image`，输出 x,y,w,h、**rx 圆角**、
填充、描边、线宽、渐变色标。
`svg_paths.py` 给 `path` 算真实包围盒（正确处理 C/Q/A 的绝对相对坐标），
按尺寸分成 frames / icons / text-runs —— 因为 Figma 把四角半径不一致的矩形导出成
`path` 而不是 `rect`，面板框全在 path 里。

## 5. 合并成一份规格：merge_spec.py

```powershell
python tools/uivision/merge_spec.py    # 默认读写 out/ 下的 首页.svg + 首页.ocr.merged.json
```

SVG 有精确几何但没有文字（已转曲），OCR 有文字但没有精确样式。
两边拼接，坐标互相校验（实测误差 <6px），产出 `out/首页.规格-合并.md`。

## 首页设计 token（已核实）

| 元素 | 值 |
|---|---|
| 面板底 | **直角矩形**（无圆角），radial `#001422@70% → #001741@80%` |
| 面板标题栏 | **切角描边线** 408.9×40，stroke 2，`#00D0E8 → #0C8CDC@50% → #2BFAEA@0%` |
| 标题右装饰线 | 263.3×16.1，stroke 2，`#11ADFF` |
| 数字下装饰线 | 63.6×16.7，stroke 2，`#639EF6 → #1978D0` |
| 选中项胶囊 | 198×38.8 **rx=16**，radial `#0051FF@50% → #4690FF@50%` |
| 数据框 | 216.2×70.1 / 373.6×90.1 **rx=8**，内层 rx=7.5 描边 `#0D79D3 → #8BCAFF → #0D79D3` |
| 顶部导航 tab | 190×37.7，stroke 1.6 `#00B3FF@65% → #00F7FF@0%`；选中态 `#FFE83D@72% → #D1A424@0%` |
| 安全运行圆环 | 73.9×79.2 stroke 2 `#437BFF → #00FFE4` + 71.5×76.1 stroke 4 `#2EF3F1 → #5B96FA` |

UGUI 落地提醒：`Image` 没有圆角参数，`rx` 只能靠 9-slice 切图 / Mask / shader 实现。

