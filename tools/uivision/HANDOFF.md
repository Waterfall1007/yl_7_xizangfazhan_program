# 项目交接文档（UI 改版）

> 给新对话用：读这个文件即可接手，无需复述历史。
> 当前进度：**首页 ✅ / 资源数字化平台 ✅（留少量装饰项）/ 安全集成平台（安全看板）✅ 六个模块，视频墙进行中**

---

## 一、环境与关键事实

- Unity 2023.1.0f1c1 / URP 15.0.6 / UGUI（Legacy Text 为主，少量 TMP）/ DOTween / XCharts / VLCUnity
- Canvas 参考分辨率 **3096 × 1204**，`m_MatchWidthOrHeight: 0`（按宽度缩放）
- Build Settings 只有两个场景：`Assets/Scenes/Start.unity`(0)、`Assets/XiZang/Scenes/xz.unity`(1)。`Assets/Scenes/Main.unity` **不在构建里**，别改错。
- 脚本编码 **GBK 为主，但也有 UTF-8 的**（`Global.cs`、`JinghangList.cs` 是 GBK；`Safe_baojingqingkuang.cs`、`shipin_qiangitem.cs` 是 UTF-8）。改脚本前先探测编码；往 GBK 文件里加中文请用 `\uXXXX` 转义或按 GBK 字节写。
- prefab / scene 是 UTF-8。

### 页面 → prefab 映射（来自场景 `xz.unity` 里 `UIManager` 的字段）

| 导航 | UIManager 字段 | prefab 资产 |
|---|---|---|
| 首页 | `shouye_panel` | `Assets/UIPerfabs/首页perfab.prefab` |
| 资源数字化平台 | `ziyuanshuzihua_panel` | `Assets/UIPerfabs/矿体panel.prefab` |
| **安全集成平台** | — | **`Assets/UIPerfabs/安全看板.prefab`**（1685 docs / 425 GameObject） |
| 设置（数据集成） | `shujupingtai_panel` | `Assets/UIPerfabs/数据集成平台.prefab` |

补充：`TOPTitle.Showziyuanshuzihua()` 除切面板外还会调用
`ModelController.Instance.ShowModel_1031Gai(Panel_Type.矿体)` 与
`UIControler.Instance.ShowUI_1031Gai(Panel_Type.矿体)`，联动 3D 矿体模型，改 UI 时不要动这两句。

---

## 二、工具（`tools/uivision/`）

### 解析与改动

| 文件 | 用途 |
|---|---|
| `prefab_tree.py` | 解析 YAML，`parse()` / `build()` 返回 docs、GO、Transform 字典 |
| `prefab_layout.py` | 算绝对矩形（`--root`、`--csv`）；给的是**存盘坐标**，不是屏幕坐标 |
| `prefab_final.py` | 算**动画结束后**的屏幕坐标（读 DOTweenAnimation，`--tweens` 打印位移）。与设计稿比对必须用它 |
| `apply_rect.py` | 按"设计绝对矩形"改节点：`--set 路径 --rect x,y,w,h`（反解 anchoredPosition/sizeDelta）；`--list 路径` 看子树并打印 `#fileID`；同名节点用 fileID 定位；`--active 节点=0` 关显隐 |
| `set_text.py` | 文字专用：rect + 字号 + 颜色 + 对齐（颜色字段是 `m_Color`，不是 `m_FontColor`） |
| `swap_sprite.py` | 改 Image 的 `m_Sprite`（强制 fileID `21300000`）/ `m_RaycastTarget` / `m_PreserveAspect` / `m_Color` / `--clear-sprite` / `--enabled` |
| `clone_node.py` | **新增节点**：克隆现成节点到指定父（`--template/--parent/--name/--index`），新 fileID 自动分配 |
| `check_prefab.py` | 结构预检：YAML 头、int64 越界、重复 id、悬空组件、是否有 GameObject |
| `check_parents.py` | 父子双向一致性（必须 A=0 B=0） |
| `check_sprites.py` | sprite 引用是否存在、`textureType 8 / spriteMode 1` |
| `fix_sprite_metas.py` | `--dir <目录> --create-missing --apply`：修 `textureType 8` + `spriteMode 1`，给无 meta 的生成（guid 由文件名决定） |
| `fix_orphan_children.py` | `--apply` 清 `m_Children: []` 后面的残影行 |
| `style_probe.py` | 读文字字号/对齐/字体/颜色 |
| `audit_page2.py` | **整页验收**：把已确认的设计值逐条 PASS/FAIL 打印（改某页后跑一遍，最省事） |

### 设计稿

| 文件 | 用途 |
|---|---|
| `svg_text.py` | 导出 SVG 全部 `<text>` 的绝对坐标/基线/字号/颜色（支持 tspan + 祖先 transform） |
| `svg_region.py` | 按矩形区域列出 SVG 元素并聚类文本行 |
| `svg_paths.py` / `svg_spec.py` | 取路径包围盒与规格 |
| `svg_images.py` | 导出 SVG 内嵌 base64 位图 |
| `shot_probe.py` | 按设计坐标裁剪截图，输出均色/亮度/>170 像素占比/主色/OCR —— **无视觉条件下的验收手段** |
| `ocr_words.ps1` | Windows OCR，输出每词包围盒 JSON |

### 素材生成（本会话新增，PIL 直接画）

`_gen_arrows.py`（列表箭头 20×10/19×19）、`_gen_checkbox.py`（选择框 19.1 / 选中态）、
`_gen_chevron.py`（树形展开三角）。统一手法：4 倍超采样画 → LANCZOS 缩到 2x → 存 PNG →
`fix_sprite_metas.py --create-missing --apply`。

### 一次性脚本（已完成使命，可参考写法）

`add_boxbg.py`（7 个模块框体底图）、`add_status_icons.py`（统计项图标）、
`fix_table.py`（报警情况表格重排）、`video_layout2.py` / `widen_videos.py`（视频墙排版）、
`anchor_buttons2.py` / `reparent_buttons.py`（全屏按钮定位）、
`center_monitor.py` / `rebuild_monitor.py`、`_hide_axis.py` / `_style_chart.py`（XCharts 配置）、
`_fit_screen.py`（VLC 视频面铺满）、`_zebra2.py`（表格斑马纹）。

---

## 三、硬规则（全是踩过的坑，按重要性排序）

1. **布局组会覆盖子节点坐标 —— "改了没变化"的头号原因。**
   `GridLayoutGroup` / `HorizontalLayoutGroup` / `VerticalLayoutGroup` / `ContentSizeFitter`
   都会在布局时重排子节点，手设的 `m_AnchoredPosition` 全被覆盖。
   本项目已踩过的位置：`videos`、`data/GameObject (1)`、报警情况 `t (1)` / `t (2)`、
   `buttons`（视频块右上角那块）、`Content`（各滚动区）。
   **遇到改不动，先查父节点有没有这些组件，先 `m_Enabled: 0` 再摆位。**

2. **绝对坐标 × 布局组 = 位置错乱。**
   `apply_rect.py` 是按**当前存盘坐标**反解 `anchoredPosition` 的。如果父节点在运行时会被
   布局组移动（例：`videoitem` 存盘 (2474.2,547.35)、运行时被摆到 (2662.7,180.06)），
   算出来的偏移就全错，子节点会跑到父节点外面。
   **跨布局组定位必须用锚点**：
   - 铺满父节点 → 锚点 `(0,0)-(1,1)` + offset 全 0
   - 钉在某角 → 锚点+轴心都设 `(1,1)`，位置写 `(-4,-4)` 这种"从角往里数"的值
   （从左往右数的 `x=324` 会被父节点宽度带偏，已验证会跑到中间。）

3. **同名/同类型组件很多，定位必须先打印所属模块路径。**
   这个 prefab 里有 **2 个 RingChart**（报警统计 / 监控设备数量统计）、7 套标题栏、
   每个模块都有 `Image (1)`。曾把图例样式改到"监控设备数量统计"上、改了三轮才发现改错对象。
   **规范：改组件前先 `path_of(fid)` 打印完整路径确认。**

4. **XCharts 的样式有三层，主题层优先级最高。**
   `m_Theme.m_Legend`（主题）> `m_Legends[0].m_TextStyle`（组件）> 图例项上的 Text。
   只改后两层会被主题覆盖 → 表现为"改了没变化"。改字号/颜色必须改**主题**那层。
   坐标轴同理：轴线 `m_AxisLine`、刻度 `m_AxisTick`、分割线 `m_SplitLine` 各自一个 `m_Show`，
   都在 `m_XAxes` / `m_YAxes` 里面；`m_DataZooms` 控制底部滚动条（`m_Enable` 是列表项，写作 `- m_Enable:`）。

5. **Text 的 `m_VerticalOverflow: 0` = Truncate。**
   框高比行高少 1px 就整行不画，表现为"文字整个消失"。能正常显示的都是 `1`（Overflow）。
   两处图例文字曾因此"消失"了半天。

6. **切图先看 alpha 直方图再用。**
   用户导出的 png 可能是**几乎全透明**的：`视频列表边框.png` 只有 1078 字节、
   alpha 最大值 127、均值 11.4、`>40` 的像素只有 44 个（0.1%）→ 铺上去等于没画。
   判据：`alpha>40 占比` 正常边框应该 >1%；体积几十 KB 以上。
   （不要擅自"提亮/改图"，用户明确要求用原图时就用原图。）

7. **运行时的节点不在 prefab 里，只能在代码里改。**
   VLC 插件会在 `videoitem/Image (1)` 下生成 `VLC Player Example(canvas)/screen`
   （RawImage + **AspectRatioFitter 1.65**）。要铺满容器必须在脚本里：关掉 fitter、
   按容器 rect 设尺寸、`SetAsFirstSibling()`（否则视频会盖住右上角按钮）。

8. **Unity 的 Prefab Mode 开着时，编译/域重载前会把 prefab 存回磁盘**，覆盖手改内容。
   证据：文件 mtime 晚于我的写入时间。规范：**先让用户关掉 Prefab Mode → 我改 → 右键 Reimport**。
   Unity 开着时也不要改 .cs（它可能先存盘再编译）。

9. **不得手写项目里没出现过的组件 guid。** 会让 prefab 导入失败（报错还会误导成父子错误）。
   已确认可用：`RectMask2D = 3312d7739989d2b4e91e6319e9a96d76`、
   `Mask = 31a19414c41e5ae4aae2af33fee712f6`、`Image = fe87c0e1cc204ed48ad3b37840f39efc`、
   `Text = 5f7201a12d95ffc409449d95f23cf332`、`Button = 4e29b1a8efbd4b44bb3f3716e73f07ff`、
   `HorizontalLayoutGroup = 30649d3a9faa99c48a7b1166b86bf2a0`、
   `VerticalLayoutGroup = 59f8146938fff824cb5fd77236b75775`、
   `ContentSizeFitter = 3245ec927659c4140ac4f8d17403cc18`、
   `LayoutElement = 306cc8c2b49d7114eaa3623786fc2126`、
   `GridLayoutGroup = 8a8695521f0d02e499659fee002a26c2`、
   `AspectRatioFitter = 6d7f0f9c5cba2a04a9f7d8f8a2e5a0b1`（未在本项目验证，慎用）

10. **Sprite 引用的 fileID 必须是 `21300000`**；写成 `11500000` 会渲染成白块。
    改 `m_Sprite` 时 guid 必须是**完整 32 位**（曾误写成带横杠的占位串，Unity 当找不到贴图）。

11. **改父节点要双向**：子节点 `m_Father` + 旧父 `m_Children` 删 + 新父 `m_Children` 加，
    之后跑 `check_parents.py`（必须 A=0 B=0）。只改一半 → Unity 报
    `Transform child has another parent` 拒绝导入。

12. **克隆节点后检查 4 项**：`m_IsActive`（会把"隐藏"一起复制）、`m_Children`、
    `m_Component`、`m_Father`。新 fileID 必须落在 int64 范围内（超过 `2^63-1` 整文件被拒）。

13. **新导入的 png 默认 `textureType: 0`**，挂到 Image 上就是白块。
    接入前跑 `fix_sprite_metas.py --dir <目录> --create-missing --apply`（保留原 guid）。

14. **Mask 在"无 sprite 图形 + `m_CullTransparentMesh: 1`"配置下不裁剪**（alpha 0 的图形会被
    剔除，写不出模板）。要裁剪用 `RectMask2D`；或者干脆关掉多余的那层 Mask。

15. **Legacy Text 字段是 `m_Text`（大写 T）**，字号/对齐/字体在 `m_FontData` 里
    （`    m_FontSize`、`    m_Alignment`：3=MiddleLeft、4=MiddleCenter）。
    用 `style_probe.py` 读，别 grep `m_text`。

16. **左右栏在 prefab 里存的是"滑入动画起点"**，直接读存盘坐标会比设计稿偏。
    `PanelBase.Show()` 把 `Left`/`Right` 的 `localPosition` 补间到 `DOTweenAnimation.endValueV3`。
    实测位移：首页 左 +426 / 右 −413；资源页 左 **+832** / 右 **−419**。比对设计稿用 `prefab_final.py`。

17. **改完必跑**：`check_prefab.py` + `check_parents.py`；重要改动前 `Copy-Item` 备份到
    `tools/uivision/backup/`（文件名带时间戳，便于回滚）。

18. **用户说"没变化"时的排查顺序**：① 父节点有布局组吗 ② 我写的时间戳是否被 Unity 覆盖
    ③ 用户是否 Reimport 了 ④ 改的组件是不是同一类型的另一个（模块路径） ⑤ 是否有运行时生成的节点。

---

## 四、首页（已完成）

- **六个模块**：标题栏切图 `barHeader.png`、标题图标、面板底图（`底框1..6.png`）、标题字号 **17**
- **今日情况**：内容按设计稿定位并居中
- **开采量统计**：`数字组`（HorizontalLayoutGroup + ContentSizeFitter，右对齐/底边对齐），
  数字字体 **DS-Digital**（`Assets/fonts/DS-Digital/`，Regular guid `afc1e109d3d1adb7dc7ba51d0482c69d`），字号 46→54
- **开采完成情况（当月/当年）**：三行带"万吨"，青/橙/白，标签 `#DAEDFE` 13，数值 19；垂直居中（两侧各 21）
- **安全运行天数**：logo 左移、底图 `安全运行天数背景图.png`、`数字组`（3650 + 天）
- **矿山介绍**：顶部 `矿山介绍标题图.png`（338×190）、正文 Mask + `TextMoveForUp` 自动滚动
- **地点选择框**：框体 `地点框底.png`（226.3×531）；行模板 `item` 198×38.8，
  普通态 `地点行底_普通.png`、悬停态 `地点行底.png`；`RectMask2D` 加在 Viewport；
  list / Viewport 用拉伸锚点
- **模块间距**：52.35；两列底部对齐（左 27.85 / 右 27.95）

### 首页遗留

- 各模块标题右侧装饰线（263.3×16.1、描边 2px `#11ADFF`）未加
- 开采完成情况的进度圆环：现状 88×89 / 内层 134×134，设计 143.9×145.1
- `ChangePoint_List` 开关逻辑反了（`if (!isactive)` 应为 `if (isactive)`）
- 字距：Legacy Text 不支持 character spacing，要精确还原得换 TMP

---

## 五、资源数字化平台（`矿体panel.prefab`，已完成主体）

- 设计稿：`tools/uivision/out/资源数字化平台.svg`；规格 `out/资源.规格.md`；实施记录 `out/资源.差距与实施.md`
- 结构：左栏 410 宽两块（全矿三级矿量 148.9~428.9 / 地质资源 486.4~1166.4）+ 226.3×531 竖排列表（457.2,115.2）；
  右栏 三率指标 148.9~329.6 / 数据台账 388.6~1151.3
- 已完成：4 套标题栏（408.9×40 / 字号 18）、4 块面板底 + 图标、模块一内容重排、
  三率/台账表头与列对齐、台账三卡、矿体列表（含树形缩进、展开箭头、滚动条）、侧边收窄等
- 遗留：
  1. 标题右装饰线（263.3×16.1 `#11ADFF` + 5.2×5.2 切角三角）
  2. 侧边背景条收窄（左 (-10,80.2) 724.9×1138 / 右 (2517.2,87.7) 591.9×1129.8，需重新切图）
  3. 右下「收起」小箭头

---

## 六、安全集成平台（`安全看板.prefab`）

设计稿：`tools/uivision/out/罗布莎/安全集成平台-安全看板-视频监控查看.svg`（3096×1204）
切图目录：`Assets/UI/安全集成平台_slices/`（模块框体、图标、标题栏 `barHeader.png` 等）

### 7 个模块框体（都放在各模块容器下第 0 位，`框体底`）

| 模块 | 框体底 rect | 切图 |
|---|---|---|
| 井巷工程（节点名 `井巷List`） | (28, 149.7) 410.3×340 | `安全看板-井巷工程.png` |
| 报警统计（节点名 `报警类型统计 (1)`） | (450.5, 148.9) 410×193.8 | `安全看板-报警统计.png` |
| 监控设备数量统计 | (28.2, 552.2) 410×180 | `安全看板-监控设备数量统计.png` |
| 监控设备状态统计 | (30.2, 785.5) 410.3×340 | `安全看板-监控设备状态统计.png` |
| 报警实时监测 | (452.5, 392.2) 410.3×340 | `安全看板-报警实时监测.png` |
| 报警情况 | (452.5, 785.5) 410.3×340 | `安全看板-报警情况.png` |
| 视频墙 | (2647.2, 148.2) 408×1011.3 | `安全看板-视频墙.png` |

标题栏统一 412×41，位置 = 框体顶 − 41；标题文字 fs16 白，x 取设计稿字形左边缘、垂直居中。

### 各模块已完成内容

**井巷工程（列表）**
- 行模板 `RYItem`：410.3 × **32.1** @ (28, 173.8)；`ItemPanel.cs` + VerticalLayoutGroup + ContentSizeFitter
- 选择框 `Toggle`：19.1×19.1，贴图 `井巷选择框.png` / `井巷选择框_选中.png`（2px `#54B9FF` 描边 + `#00397F` 填充 + 6×6 `#1DCCFF` 方块）
- 行内文字：fs16 **白色**，左对齐
- 树形缩进靠 `SBList.SetItemParent` 的 `padding.left = downArrow.sizeDelta.x = 51.9`，不要改这个宽度
- 展开三角：`ArrowButton` 保持 51.9×32.1（提供缩进量）但图片 alpha 0；真正的三角是子节点 `chevron` 20×10 @ (85.45,184.85)
- `JinghangList.cs` 末尾一次性 LateUpdate：**叶子行隐藏三角 + 文字左移 13.87**；父节点三角点击时 DOTween 旋转 ±90°

**报警统计**
- 环形图：外圆 `Image (2)` (482.5,164) 163×163；`RingChart` (489,**165.5**) 150×150（比圆心高 5，抵消内部偏移）；十字底图 `Image (3)` 隐藏
- 图例：fs **13**、`#B9D6EE`（改的是主题 `m_Theme.m_Legend`）
- 「今日」「报警总数」已隐藏（`m_IsActive: 0`）

**监控设备数量统计**：环图 + 「今日」隐藏

**监控设备状态统计**
- 3 个统计项：图标 30×27 @ (54.5/193.3/335, 815.5)、名称 fs12 白（x 100.7/241.4/382.9）、数值 fs20 白、底部光环 45×21.2 @ (47/186/327.5, 834.8)
- 柱状图 `chart` (30, 890) 410×215；轴线/刻度全关，**Y 分割线开**、颜色 `#192A40`；文字色 `#E6F0FF`；标题「BarChart」已清空

**报警实时监测**
- 4 个统计项（2×2）：**容器 = 圆环 = 75×75**（同心才能让旋转装饰不偏心）
  @ (547,466) / (693,468.5) / (547,593.5) / (693.5,593)
- 名称 fs14 `#C6D8EA`、数值 fs18 白；装饰图 `绿色装饰@2x.png` 旋转 +90°
- 顶部图例：圆点 10×11 @ (496,429) / (568,429)，文字 fs14 `#BFD6EC`，**必须 `m_VerticalOverflow: 1`**
- `视频监控` 那一项隐藏（设计只有 4 项）

**报警情况（表格）**
- 表头 `t (1)`：(460.7, 794.4) 394×40，底图 `#E2F5FD` **10%**，四列 x 472.4 / 573.2 / 674.1 / 774.9，fs16 白
- 行模板 `t (2)`：(460.7, 834.4) 394×40，列 x 472.4 / 589.2 / 676.6（fs14 白）/ 788.6（fs14 `#FF1A1A`）
- 滚动区 (460.7, 834.4) 394×291
- **斑马纹**：`rgba(45,115,225,0.24)` / 全透明交替，在 `Safe_baojingqingkuang.cs` 回调里按 `i % 2` 给行底上色（功能代码，保留）
- 表头/行模板上的 HorizontalLayoutGroup 已关

**视频墙**
- `videoitem` 377×213（贴图 `视频列表边框.png`）
- 容器 `Image (1)`：337×189 @ 相对列表项 (20, −12)（左右 20 / 上下 12）
- 四块运行时位置 180.06 / 424.92 / 669.78 / 914.64（`videos` VLG：padding 上下 31.86、spacing 31.86、ChildControlHeight 0、ForceExpandHeight 0、Alignment UpperCenter）
- 全屏按钮：挂到**容器 `Image (1)` 下**，锚点 (1,1) + 轴心 (1,1) + 位置 (−4,−4)，9×9
- `shipin_qiangitem.cs`：`FitVideoScreen()` 协程找 `screen` → 关 AspectRatioFitter → 按容器尺寸铺满 → `SetAsFirstSibling()`
- 收起 (2585.4, 566.2) 42×297、指南针 (2521.7, 1014) 100×100 —— 左移过，与模块保持 12px 以上间距

### 安全集成平台遗留

- 视频块边框切图偏淡（`视频列表边框.png` alpha 均值 11.4），如需更明显要重新导出
- 全屏图标 9×9 偏小，设计稿若更大需同时调内缩
- 井巷列表行左侧装饰（设计稿青色圆点 / 竖条）未加
- 监控设备数量统计的环图图例样式未按设计稿细调

---

## 六之二、视频监控页 `视频panel.prefab`（进行中，2026-12-08）

设计稿：`out/安全集成平台-视频监控.svg` / `@2x.png` / `视频监控.spec.md`。
拆三个模块：① 左上 tab 条 + 井巷列表面板 ② 设备数量统计 ③ 视频墙（复用安全看板）。

### ① tab 条 + 井巷列表面板 —— 已完成

- 新增 `Left/bg/tab条`（第 0 子）：`视频监控-设备列表.png`（guid `536863db914b7db1e041b43386e7bb4c`）@ (29.2,123.3) 408×47，raycast 0。
  **注意两个文件名是反的**：高亮在右 tab 的是 `视频监控-设备列表.png`；`视频监控-井巷工程.png` 才是左侧高亮版。
- 新增 `Left/bg/面板底`（第 1 子）：`安全集成平台-视频监控-列表框.png`（guid `f9607fe817113ef408ba6c941d11945f`）@ (28.2,177.2) 410×550.2，raycast 0。切片只有底色（alpha 均值 0.616），无文字无复选框。
- `Left/bg/Image (1)`（旧左框底图）alpha→0；`井巷List/Image`（旧表头）、`井巷List/搜索`、`搜索输入`、`暂无数据` 均 inactive（后三者本来就不显示）。
- `Changebuttons` @ (29.2,123.3) 408×47，**HorizontalLayoutGroup 已 m_Enabled 0**（否则子节点坐标被覆盖）；子 `井巷工程` 216.7×47 / `设备列表` 217×47 @220.2，两者 Image alpha→0（底图由 tab条 提供），文字 fs16 `#D1DEEF` MiddleLeft，x 分别 94.1 / 296.7。
- 列表容器全部搬进面板：`井巷List`/`DeviceList` (28.2,177.2) 410×550.2；`Image`/`ScrollRect`/`Viewport` (28.2,195) 410×528；`Content` (28.2,195) 410×0。
- 行模板 `RYItem`/`ContentPanel` 410×32 @ (28.2,195)；`Toggle`/`Background`/`Checkmark` 19.1×19.1 @ (63.9,201.4)（Background=`井巷选择框.png` `e33de06c…`，Checkmark=`井巷选择框_选中.png` `af246337…`，与设计稿逐像素一致）；行文字 (119.2,196.2) 300×30 fs16 白 MiddleLeft。
- `ArrowButton` (76.8,195) **55.3**×32，Image alpha→0；新增子节点 `箭头` 18.9×9.4 @ (95,207)（`井巷箭头_下.png` `e6c48cfd…`）。
  **55.3 不能改**：`ItemPanelBase.SetItemParent` 用父行箭头宽度做子行 VLG padding.left，叶子行再 −13.87，故叶子文字 x = 119.2 + 55.3 − 13.87 = 160.63 = 设计稿 160.6。
- 设计稿列表：15 行、行距 32.05、根行文字 top 202.6、叶子行 top 238.9 起、复选框 x 63.9（根）/119.2（叶）。
- 校验：`check_prefab` OK（874 docs / 215 GO）；`_probe_dangling` 的 8 处「GO 没有 Transform」在备份里同样存在（嵌套 prefab 剥离），非新增问题。
- 几何复核：`_align_panel.py` 在 ±6px 网格搜索最佳位移 = (0,0)，残差 9.19（仅文字像素），说明面板/切图位置正确。

### 模块② 设备数量统计面板（2026-12-08 完成）

- 新增 `设备状态统计/面板底`（第 0 子）：`安全集成平台-视频监控-设备数量统计.png`（guid `c8661aab5b77524489a65121bd4cc095`）@ (28.2,785.5) 411×340，raycast 0。
- 新增 `表头`（第 1 子）：`barHeader.png`（guid `4b03f25e542e8084e8aafe5efc3621e9`）@ (28.2,745) 412×41；这张切片只有 HUD 线条，**不含标题文字**。
- 新增 `图标`（第 2 子）：`监控设备数量统计.png`（guid `c299a949524aa9243b66492069b3e0e8`）@ (24,740) 43×41。位置由 0.8~2.6 倍尺度扫描得出（最佳 scale 1.9、alpha>200 像素残差 3.39）；早先按「墨迹 bbox」算出的 50.5×40 / 45×43 都是被邻近表头亮渐变污染的结果，不要再用。
- 旧表头 `Image (1)`（382×62 @32.2,830.2）是 `接入总数` 的父节点，只做 alpha→0，**不能关 GO**，否则六边形整组消失。
- `接入总数` 容器与新子节点 `接入总数底`（`接入总数.png` guid `08e41b97c40bc72409fffb96415d38e6`）都放在 (45,848.5) 158×171。**先移父、再摆子**：`apply_rect` 按父节点当前矩形反解局部坐标，顺序反了子节点会被父节点再带偏一次。
- 标题 Text「设备数量统计」(68.5,751.8) 120×30 fs16 白 MiddleLeft。
- 图例：XCharts 自带 `legend0` 已 inactive（它的位置被约束在图表矩形内，落不到设计稿的 y1052.5）；改成静态 `图例底`（`图例胶囊.png` guid `35e181ac10da3f726383ddfeca108b6d`，31×15 @ (260,1052.5)，胶囊是全圆角纯色 `#0B8DFD`）+ `图例文字`「普通摄像头」(303.5,1046.3) 120×30 fs16 白。
- 圆环：`RingChart` @ (238,842.25) 170×170；serie `m_Center [0.5,0.5]`、`m_Radius [0.4074,0.4985]`。**XCharts 半径语义**（`Assets\XCharts\Runtime\Helper\SerieHelper.cs` 的 `UpdateCenter`）：`runtimeOutsideRadius = radius[1] <= 1 ? minWidth * radius[1] : radius[1]` —— ≤1 时是相对 min(宽,高) 的**比例，不是半宽**；center 同理。设计稿实测环外径 169.5 / 内径 138.5（沿 y=927 扫描：外 238~407.5、内 253.5~392），故 radius = [69.25/170, 84.75/170]。
- **`接入总数.png` 已由用户重新导出为干净底图（158×171，无数字）**（2026-12-08 12:14）。现在：容器 `接入总数`(RT `6882171491470933142`) 自己的 Image 换成 `08e41b97c40bc72409fffb96415d38e6`（raycast 0），先前加的 `接入总数底` 子节点 **active=0**（两个 Image 同矩形同图会叠出偏亮）；`data`(数字) / `Text (Legacy) (1)`(个) / `Text (Legacy) (2)`(接入总数) 三个文字节点**重新 active=1**，位置 fs 对齐设计稿：数字 (85,893) 60×44 fs32 `align=5`(MiddleRight，右边缘 145)、`个` (145,909.3) 40×30 fs16 `align=3`、`接入总数` (101.5,923.8) 80×30 fs16 `align=3`。
- `shipin_shebeizhuangtaitongji.cs` 的 `zaixian_` 字段指向 **`6882171491985861271`**（就是 `data` 那个 Text），所以运行时数字会实时刷新，编辑器里静态显示 81。
- 校验：`接入总数.png` 与设计稿六边形（排除文字像素）mean diff 10.19，残差集中在 cols 56..118 = 设计稿的「81 / 接入总数」文字区 → 六边形几何正确。
- 校验：`check_prefab` OK（898 docs / 221 GO）；`_mock_mod2.py` 合成比对 mean|diff| 7.99、>32 像素 10.73%（残差集中在文字与环内沿，几何正确）。备份 `backup/视频panel.pre-mod2-*.prefab.bak`。

### 新增工具

- `_probe_parent.py <prefab> <RectTransform fileID>`：打印父链及各层绝对矩形（注意 `layout()` 的 rect 是**底朝上**坐标，`apply_rect --list` 显示的才是顶朝下）。
- `_mock_mod2.py`：模块②的切图合成比对（含环近似），`_cmp_slices.py`：把几张切片并排合成看内容。
- `_gen_capsule.py`：生成图例胶囊 `图例胶囊.png`（62×30 @2x，全圆角 `#0B8DFD`）。
- `_erase_count.py`：尝试擦除 `接入总数.png` 里烘焙的数字（当前未采用，留作参考）。
- **`gen_meta.py --only-missing` 会把不认识的切片改名成 `待确认_<W>x<H>.png`**（我的 `图例胶囊.png` 就被改成了 `待确认_62x30.png`）。新增自造贴图时不要用它：复制一张模板 `.meta`、把 `guid:` 换成新的 32 位即可（`textureType: 8`、`spriteMode: 1`）。

- `set_comp.py`：按脚本 guid 开关某节点上的组件（布局组/ContentSizeFitter/Mask 等），`--node <路径|子串|RectTransform fileID> --guid <guid> --enabled 0|1`，`--list-comps` 列组件。
- `_probe_children.py <RectTransform fileID>`：打印该节点的 m_Children 顺序（绘制顺序）与 inactive 标记。
- `_probe_go.py <prefab> <名字子串> [--scripts]`：列 GO 组件并解析脚本/sprite 路径。
- `_mock_mod1.py` / `_align_panel.py`：把切图按 prefab 里的矩形合成后与设计稿比对，用来在没有 Unity 截图时验证几何。
- `fix_sprite_metas.py` **必须在项目根目录运行**（模板路径相对），否则报「找不到可用的 Sprite meta 模板」。

### 模块③ 视频墙（2026-12-08 完成）

做法：**不搬 YAML，改成「克隆节点 + 重新挂父 + 整棵同步字段」**，因为两边节点集同源（同批 fileID），只是排版与脚本不同。

1. `clone_node.py` 以 `Right/bg (1)/视频墙/Image (1)` 为模板克隆 `框体底`（挂 `视频墙` 下 index 0）、`图标`（挂 `Image (1)` 下 index 0）。
2. `reparent.py` 把 4 个 videoitem 的 `全屏`/`移除` 从 `.../buttons` 挂到 `.../Image (1)`（index 0 / 1）。
3. `sync_subtree.py 安全看板.prefab 视频panel.prefab 视频墙` → 44 节点全匹配、122 文档更新。
4. 结果与安全看板**逐字段一致**：`框体底` (2647.2,148.2) 408×1011.3 `安全看板-视频墙.png`；`Image (1)` (2647.2,107.2) 412×41 `barHeader.png` 锚点/轴心 (0,1)；`图标` (2640.2,109.7) 49×43 `视频墙.png`；标题「视频墙」fs16；`videos` (2662.7,653.9) 377×0 + VLG + CSTF；4×`videoitem` 377×213 `视频列表边框.png`，其 `Image (1)` 337×189 `视频本体.png`；`全屏` 9×9 pos(-4,-4)、`移除` 9×9 pos(-17,-4) 且 **active=0**。
5. 脚本保持视频panel 自己的 `shipin_shangqiang.cs` / `shipin_shangqiang_item.cs`（上墙/下墙 + 后台 `tmVideo_Update` 同步），**不换成安全看板的 `shipin_qiang.cs`**（那只读展示，会丢功能）。
6. **「移除/下墙」按钮的最终决定（2026-12-08，用户拍板）：照设计稿隐藏**。原因：设计稿每块视频右上角只有一个「全屏」图标（2x 图放大确认），设计师没画这个按钮；它来自旧「西藏发展」页的 prefab 残留，安全看板里同样 inactive。全项目搜 `yichu_bt` / `RemoveVideo` 只有这一处 UI 绑定，所以页面上暂时没有下墙入口——需要时再从后台或另开入口；`shipin_shangqiang.cs` 里原作者的注释 `//页面需要更改下墙` 也说明这块本就要改。
7. 校验：`check_prefab` 906 docs / 223 GO OK；`_probe_dangling` 仍 8 处（VLC 嵌套实例 stripped，与备份同）；父子对称性 8 处 `m_Father: 0` 也是同一批。备份 `backup/视频panel.pre-mod3-20261208-121029.prefab.bak`。

### 底部二级 tab 条 —— 已在场景里做好，无需改

- 归属：`xz.unity` → `Canvas/Perfabs/二级按钮/安全集成平台 1`（GO 1886824956783774145，transform 1886824956783774150），`安全集成平台 1` 与同级的 `生产管控` 在场景里都是 **inactive，由代码按页面激活**，所以不能当成「坏了」。
- 6 个 tab 已是 **fs20**，文字正确：安全看板 / 视频监控 / 人员定位 / 环境监测 / **监测监控**（GO 名还叫「水质监测」，但 Text 的 `m_Text` 已经是「监测监控」，与设计稿一致）/ 通信联络系统；局部 x 依次 80.75 / 282.8 / 484.85 / 686.9 / 889.17 / 1103.4，尺寸 161.5~203.2×44.1。
- 另有 3 个 inactive 残留：`通讯联络系统`(143×56, fs18)、`消警`、`复位`。
- prefab 里那份旧 4 按钮 `GameObject`（`安全看板.prefab` 与 `视频panel.prefab` 都在 (1182,1096) 100×100，inactive）保持 inactive 即可，与安全看板一致。

### 新增工具（模块③）

- `reparent.py`：`python reparent.py PREFAB --child "a/b/c" --parent "a/b" [--index N] [--dry-run]`，双向改父子并做环检测。
- `sync_subtree.py`：`python sync_subtree.py SRC.prefab DST.prefab 根节点名 [--dry-run]`，把源 prefab 某子树的视觉状态（GO active、Transform 锚点/位置/尺寸/轴心、Image sprite/color/raycast/preserveAspect、Text 文本/颜色/FontData、VLG/HLG/Grid/CSTF 参数）复制到目标同名子树；**不碰脚本**。
  - 三个坑：① 整体重序列化会丢 `%YAML 1.1` 与 `stripped` → 必须按文档区间就地替换；② `field_block()` 要求行尾 `\n`，文档最后一行（常是 `m_Pivot`）会漏掉 → parse 时给 body 补 `\n`；③ `key_of()` 返回 `"114:<guid>"` 而 `SCRIPT_FIELDS` 用裸 guid → 组件字段全不复制。
- `_probe_subtree.py <prefab> <根节点名> [--depth N]`：打印子树（含 `pos=`/`sd=`），用于两个 prefab 对拍。

### 待做

- 视频监控页三大模块（① tab+井巷列表 ② 设备数量统计 ③ 视频墙）均已落地，底部 tab 条在场景里本就正确 → 本页只剩「用户 Unity 截图后按实际渲染微调字号/行位」。
- 已知可选项（用户暂不处理）：`移除/下墙` 入口缺失（照设计稿隐藏）；`接入总数.png` 已换成干净底图后数字恢复实时；`面板底`/`表头`/`图标` 等切图沿用现有切片。

---

## 七、全局遗留

1. **字体统一替换** —— 用户会统一导出替换，目前不要动字号以外的字体
2. 首页/资源/安全的模块标题右侧装饰线（263.3×16.1 `#11ADFF` + 切角三角）

---

## 八、验收习惯

- 改完先 `audit_page2.py`（有对应页面时）/ `check_prefab.py` / `check_parents.py`
- 看不到画面时用 `shot_probe.py` 按设计坐标采样截图，比"猜"可靠
- 用户发截图时，用像素分析（alpha/亮度/聚类）反推实际尺寸与偏移，不要凭感觉调数值

---

## 九、视频监控页修正轮（2026-12-08 12:3x，用户 Unity 截图反馈）

用户三条意见与处理：

### 1) tab 切换要换背景图
两个 tab 各带一张「整条」底图，分别挂在它控制的列表下，随 `ButtonManager` 的 SetActive 自动显隐，**不需要改脚本**：
- `Left/bg/井巷List/tab条_井巷`：(29.2,123.3) 408×47，sprite `视频监控-井巷工程.png` guid `99789c8605e7382e8a9cc75c5d53e26c`（左 tab 高亮）
- `Left/bg/视频列表/tab条_设备`：同矩形，sprite `视频监控-设备列表.png` guid `536863db914b7db1e041b43386e7bb4c`（右 tab 高亮）
- 原 `Left/bg/tab条` active→0。

**切片命名是对的**（`_tab_slices.py` 量左右半区平均亮度）：`左上列表header-井巷工程.png` / `视频监控-井巷工程.png` 左半亮（165.3 vs 104.9）；`…-设备列表.png` 右半亮（104.9 vs 165.0）。早期用模板匹配误判过一次，别再用低阈值 bbox 判断高亮在哪一侧。

### 2) 饼图假数据 + 尺寸边距
- serie 里本来就有 3 条遗留假数据（`dgdf ` / `asdas` / `ghg`，值都是 74）→ `_fake_ring.py` 改成单段：`普通摄像头=81`，另两条 `m_Ignore: 1` + 值 0（与设计稿「单段环 + 图例只有普通摄像头」一致）。
- `m_Radius` 由比例 `[0.4074, 0.4985]` 改为**绝对像素 `[69.25, 84.75]`**：`SerieHelper.UpdateCenter` 里只有 `radius <= 1` 才乘 `min(chartWidth, chartHeight)`，>1 直接按像素，这样不受图表内边距影响。设计稿实测：外径 169.7、内径 138.5、环宽 15.5。
- **XCharts 的 serie 数据不是独立 GO**，而是内联在 chart 组件（`RingChart` 的 MonoBehaviour `7049871747234740403`）的 `m_Series` 里 → 改数据要改 chart 组件那个 doc。
- 六边形 `接入总数` 复核：设计稿 SVG path `46,849.7 155.3×167.5`、stroke `#098EFE` sw2 → 外沿 44..203.3；prefab 里 sprite 158×171 @ (45,848.5) → 45..203 ✓；环 238..408 ✓；图例胶囊 260..291 @1052.5 ✓；六边形右沿到环左沿 35px，与设计稿一致。

### 3) 视频墙效果不同 + 收起/指南针位置
- `收起`、`指南针 (1)` 用 `sync_subtree.py 安全看板.prefab 视频panel.prefab <节点名>` 整棵同步：收起 → (2585.4,566.2) 42×297；指南针 → (2521.7,1014) 100×100。
- **白块真正原因**：`视频本体.png` 是纯白 100% 不透明占位图；安全看板靠 `shipin_qiangitem.cs` 的 `FitVideoScreen()` 协程把 VLC 生成的 `screen` 对齐并铺满 `Image (1)` 才把它盖住。`shipin_shangqiang_item.cs` 原来没有这段逻辑 → 已把同样的 `FitVideoScreen()` + `FindDeep()` 移植进去（`Start()` 里 `StartCoroutine`），上墙/下墙/`remove_call` 逻辑未动。
- 改 `.cs` 后要等 Unity 编译；prefab 要 Reimport。

### 本轮新增工具
`_bbox.py`（PNG alpha 包围盒）、`_rects.py <prefab> <fid...>`（锚点/尺寸/位置）、`_print_doc.py <prefab> <fid> [行数]`（打印某个 fileID 的 YAML 块）、`_serie_data.py <prefab> <chartFid>`（列出 XCharts serie 每条数据的名字与值）、`_fake_ring.py <prefab> <chartFid> "名字=值" ["!名字=值"...]`（灌假数据，`!` 前缀=把该条 `m_Ignore` 设为 1）、`_tab_slices.py`、`_cmp_mod2.py`（在三联图里量环尺寸）。

坑：`_fake_ring.py` 第一版用 `"--- " + "--- ".join(parts)` 重组全文，会在文件最前面多写一个 `--- `，Unity 直接报「文件不是以 %YAML 开头」；正确写法是 `parts[0] + "".join("--- " + p for p in parts[1:])`。


## 十、视频监控页收尾（2026-12-08 下午）：localScale 才是尺寸问题的根因

### 1) 两处 localScale（这次终于对上了设计稿）
- `Left/bg/设备状态统计/Image (1)/接入总数` 的 RectTransform 是 **`m_LocalScale: 0.5`** → 里面的六边形底图（`接入总数.png` 158×171）和三个文字全被缩到一半，实测只有 76×84，用户反馈「接入总数小了很多」就是它。改成 `{x: 1, y: 1, z: 1}` 后按设计尺寸渲染。
- `Right/bg (1)/视频墙/videos/videoitem`（4 个）的 RectTransform 是 **`m_LocalScale: 2`**，而 `安全看板.prefab` 里是 1 → 377×213 的块被放大成 754×426，四块互相压住并溢出框体，这就是「视频墙尺寸很离谱、超出框体」的真因。改成 1 后正常。
- **教训：`sync_subtree.py` 只同步锚点/位置/尺寸/组件字段，不同步 `m_LocalScale`。** 跨 prefab 复刻后必须单独核对缩放，否则「样式完全复刻」做不到。排查任何「尺寸不对/比设计稿小一半或大一倍」的问题，第一步先看 `m_LocalScale`，别急着量锚点。
- 一次性列出所有非 1 缩放的脚本：`tools/uivision/_set_scale.py`（顺带打印每个非 1 缩放的 RectTransform 属于哪个 GO）。

### 2) 饼图（XCharts 环）最终结论
- 配置全部正确仍不绘制：serie `m_Type: 8`(Ring)、`m_Center [0.5,0.5]`、`m_Radius [69.25, 84.75]`（绝对像素）、数据单段 81、`m_Show: 1`、`RingChart`/`painter_0` 都 active、`DrawSerieRing.DrawSerie` 的入口条件也满足 → 一个像素都不画。**结论：这个工程里的 XCharts 环离线改配置改不出来，别再耗时间。**
- 替代方案（已实现并验证可见）：从设计稿 @2x 直接抠环 → `Assets\UI\安全集成平台_slices\环-普通摄像头.png`（340×340，几何遮罩只保留环带：外径 169.5 / 内径 138.5），放在 `Left/bg/设备状态统计/环`，(238, 842.25) 170×170。生成脚本 `_gen_ring.py`。
- 设计稿的环**顶部本来就有缺口**（中列扫过，顶部 40 行无蓝色像素），贴图忠实还原了它，不是 bug。
- 用户确认尺寸对之后要求**清除静态环 + 假数据、恢复数据获取**：`_cleanup_ring.py` 做三件事 —— ① `环` 节点 `m_IsActive: 0`（节点与贴图保留，方便回退）；② `RingChart` 节点恢复 active；③ 环的 serie `m_Data` 清空成 `[]`（原来那 3 条 `普通摄像头=81 / 智能摄像头=0 / 其他=0` 已删，共 612 行）；④ `shipin_shebeizhuangtaitongji.cs` 的 `Start()` 恢复成 `ringChart.ClearData(); StartCoroutine(RefushData());`。
- 现在这个面板是「RingChart 接真实数据」的状态。**如果运行时环还是不显示，就说明 XCharts 环在本工程里确实不工作，把 `环` 节点重新 active 即可立刻看到设计稿效果**（或者以后改成代码画环）。

### 3) 其它本轮踩坑
- 写 prefab/scene 一律 `encoding='utf-8'`、`newline=''`、**不带 BOM**；带 BOM 会让 `check_prefab.py` 报「文件不是以 %YAML 开头」。
- 用 CLI 给 `clone_node.py --name` 传中文时，写进 prefab 的 `m_Name` 可能是**未转义的原始 UTF-8**（其它地方都是 `\uXXXX`）。用 `[System.IO.File]` 或 python 检查「非 ASCII 字节数」，非 0 就改成转义形式。
- `apply_rect.py --set/--active` 只认**名字路径**（如 `Left/bg/设备状态统计/环`），传 fileID 会报 `0 matches`。
- 读 .cs 判断换行必须用 `io.open(..., newline='')`，否则 CRLF 被统一成 LF，按 `\r\n` 拼的替换串永远匹配不上（这次因此走了兜底分支）。
- PowerShell 里 `python -c "..."` 打印含 `✓` 等字符会 `UnicodeEncodeError: 'gbk' codec`（控制台编码），要么设 `PYTHONIOENCODING=utf-8`，要么改用 `read` 工具看文件。
