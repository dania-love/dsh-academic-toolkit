# 11 · MATLAB / Origin 学术制图权威资料学习：规范、默认参数、GB 标准与博士/卓越工程师做法

> 时间：2026-12-24（第 95 轮）。触发：主人指示停止「逐图 ≥95% 仿制」训练，改为广查权威论文与数据，学习
> 「如何避免 AI 味儿 / 常用参数与设定 / 有无 GB 标准 / 博士生与卓越工程师怎么画」。
> **来源分级**：★官方文档（MathWorks、OriginLab）｜◆标准原文/权威平台（国家标准全文公开系统、CY/T、GB/T）｜◇期刊/高校/实验室公开指南（经验性）｜○社区/开源指南（仅作参考）。
> 凡标「未取到全文 / 仅搜索摘要」的，均未据此写硬数字。所有 URL 均为 2026-12-24 查阅。

---

## 0. 一句话结论

**「AI 味儿」不是玄学：它多半就是软件默认样式直接搬进论文的结果**——MATLAB 默认 0.5 pt 线宽、10 pt 字号在缩到栏宽后变成 ~4.7 pt；Origin 2025b 起默认改成宽页面、小边距、图层框、粗轴线、刻度重叠自动转 45°。权威规范（Elsevier、Nature、CY/T 171-2019、GB/T 7713.2-2022、多所高校学位论文格式）给出的都是**按最终印刷尺寸定字号/线宽、少颜色、多编码（形状/线型）、内向刻度、细浅网格、封闭或简化边框、统一字体、矢量导出**。照这些做，图自然「不像 AI」。

---

## 1. 为什么默认样式会出「AI 味」（有数字的）

| 现象 | 数字/事实 | 来源 |
|---|---|---|
| MATLAB 默认线太细、字太小 | `LineWidth` 默认 **0.5 pt**；`MarkerSize` 默认 **6**；`FontSize` 默认 **10** | ★ MathWorks 文档（R2023a RF/Axes 属性页） |
| 缩到栏宽就变小字 | 10 pt 标签在 7 in 图上、缩到 3.3 in 栏宽 → 约 **4.7 pt**（低于期刊 6–8 pt 下限） | ◇ hanlulong/matlab-plot-skill 指南 |
| 默认线宽不够 | 建议数据线 **1.2–1.5 pt**、marker **6–8**；Springer 要求线宽至少 **0.1 mm（0.3 pt）** | ◇ hanlulong 指南；◇ Springer Nature 投稿指南 |
| Origin 2025b 默认变了 | 图页更宽（宽高比变）、页边距更小、轴标题/刻度字号变了、**图层框默认出现**、轴线变粗、刻度标签重叠时**自动转 45°** | ★ OriginLab FAQ-1219（2025-08-05） |
| 恢复经典外观 | Preferences: Graph Options → Reset → **Reset All to Classic**（可只恢复 layout：Layout 标签） | ★ OriginLab FAQ-1219 |
| 默认色序 | R2014b 起 7 色：`[0 0.4470 0.7410] / [0.8500 0.3250 0.0980] / [0.9290 0.6940 0.1250] / [0.4940 0.1840 0.5560] / [0.4660 0.6740 0.1880] / [0.3010 0.7450 0.9330] / [0.6350 0.0780 0.1840]`；R2025a 浅色主题默认 `"gem"` 调色板（色值略改：首两色 `[0.066 0.443 0.745]` / `[0.866 0.329 0]`） | ★ MathWorks 默认颜色表；◇ MATLAB Answers 157762；◇ 社区 PR 提及 colororder 版本历史 |
| 默认色图 | R2014b 前默认是 `jet`（彩虹色，MathWorks 自评「不感知均匀」），之后默认 `parula`；`sky`/`gray` 适合顺序数据；**避免 jet/hsv** | ★ MathWorks 白皮书《Rainbow Color Map Critiques》 |

> 注：MATLAB 默认值随版本/平台变（官方写「默认字体取决于操作系统和区域设置」），以上是文档给出的通用默认。

---

## 2. 期刊与出版社的硬性数字（英文期刊投稿）

| 项目 | 数值 | 来源 |
|---|---|---|
| Elsevier 正文文字（图上） | 成品尺寸下 **7 pt**；上下标不小于 **6 pt**（经验法，非硬规定，某些底纹需 10 pt） | ◆ Elsevier「Artwork sizing」 |
| Elsevier 栏宽 | 最小 **30 mm**、单栏 **90 mm**、1.5 栏 **140 mm**、双栏 **190 mm**（对应 300 dpi 像素 354 / 1063 / 1654 / 2244） | ◆ 同上 |
| Elsevier 分辨率 | 半色调 **300 dpi**；组合图 **500 dpi**；线条图 **1000 dpi**（`Pixels = DPI × 英寸`） | ◆ 同上 |
| Nature 栏宽 | 单栏 **89 mm**、双栏 **183 mm**；1.5 栏 **120–136 mm** | ◇ Nature Manuscript Checklist / Final artwork 指南 |
| Nature 字体 | 全部**无衬线**，首选 **Helvetica 或 Arial**，全文统一；分图标签 **8 pt 粗体、正体 a, b, c** | ◇ Nature Final artwork 指南 |
| Nature 格式 | 线图/矢量优先 **EPS/PDF/PS/AI**；照片 **TIFF**，最低 **300 dpi**；不接受 JPEG/PNG/PPT 等（须转换） | ◇ 同上 |
| Springer Nature | 矢量优先 **EPS**；线图位图最低 **1200 dpi**；所有线宽至少 **0.1 mm（0.3 pt）**；含字体须嵌入 | ◇ Springer 期刊投稿指南（Artwork and Illustrations Guidelines） |
| AIP（JASA） | 图上标签字号 **≥8 pt**；MATLAB 默认 10 pt 缩版后会低于 8 pt，作者应主动调大 | ◇ AIP《Preparation of Graphics for Publications with Matlab》（**全文 403 未取到，仅搜索摘要**） |

## 3. 国标与行业标准（中国：有 GB / CY 标准，但不是「专门的制图参数标准」）

### 3.1 GB/T 7713.2—2022《学术论文编写规则》◆
- **5.2.4 编号**：图、表、公式一律用阿拉伯数字依序连续编号（图1、图2…）。
- **5.4.3 图题**：置于图编号之后，**空 1 个汉字间隙**；图编号与图题**居中置于图的下方**；图注多条且需编号时用阿拉伯数字加后半括号或圈码，置于被注对象右上角，图注末尾加「。」。
- **5.4.4 坐标曲线图**：
  - 标目置于横、纵坐标轴**外侧**，一般居中排；横标目自左至右；纵标目自下而上（「顶左底右」），右侧纵坐标标目排法同左侧。
  - **量的符号或名称/单位符号**：如 `c_B/(mol/L)`、`BMI/(kg/m³)`。
- **5.3.5**：单位用国际符号、**正体**；数值与单位符号之间留空隙（`20 ℃`、`1.84 g/mL`）。

### 3.2 CY/T 171—2019《学术出版规范 插图》（新闻出版行业标准）◆
- **构成**：图、图号、图题、图注。图题宜有、准确简明。
- **图注**：图注分图元注与整图注；**图例是给出图中符号、图形、色块、比例尺等名称和说明的图元注，图例系统应完备、一致**（5.2.4.3）。
- **指引线**：间隔均匀、排列整齐，**不得相交**；可画折线但**只可曲折一次**（5.2.4.5）。
- **6.5 坐标曲线图**：坐标轴、标值线画法规范，**标目、标值、坐标原点应标注完整、规范、统一**；若坐标轴是定性变量（无标值线/标值）→ 原点用字母「O」、轴末端按增量方向画箭头；若已给出标值线和标值 → 原点用阿拉伯数字「0」或实际数值，**不宜画增量方向箭头**；标目与被标注轴平行，居中排印在坐标轴和标值的外侧，形式「量的符号或名称/单位符号」。
- **6.12**：全书/全刊的图号、图题、图注写法格式统一；同一内容的表示方法、同类图的画法、指引线的表示方法一致。

### 3.3 其他相关标准（没有「科研数据图专用 GB」，以下是搭得上的）
- **GB 3100 / GB/T 3101 / GB/T 3102**（量和单位）：CY/T 171 的规范性引用；GB/T 7713.2 §5.3 要求。
- **GB/T 4457.4—2002《机械制图 图样画法 图线》**：工程图样用粗、细两种线，**粗:细 = 2:1**（2002 版由 3:1 改 2:1）；线宽系列 0.13/0.18/0.25/0.35/0.5/0.7/1/1.4/2 mm；机械图优先 0.5、0.7 mm。→ 用于**机械/工程示意图、框图**，不是数据曲线图。
- **GB/T 4728.2—2018 / .4—2018《电气简图用图形符号》**：等同采用 IEC 60617，用于电气原理图符号。
- **GB/T 7714—2015 → GB/T 7714—2025**（参考文献著录）：国家标准全文公开系统显示 **GB/T 7714-2025 现行（2025-12-02 发布，2026-07-01 实施）**；GB/T 7714-2015 状态为**废止**（2026-07-01 起）；2025 版对应 ISO 690:2021，新增预印本、数据集等著录。→ 写论文时参考文献格式要跟着换（与画图无关，但同属「规范」）。
- **没有查到**：名为「科研绘图国家标准」或「卓越工程师绘图规范」的专门标准。数据曲线图的「规范」来自 GB/T 7713.2 + CY/T 171 + 期刊/高校格式要求三者的叠加。

---

## 4. MATLAB 常用参数与设定（官方 + 经验）

### 4.1 官方默认（★）
| 属性 | 默认值 | 备注 |
|---|---|---|
| `LineWidth` | **0.5 pt** | 轴/线/标记边宽单位都是 pt |
| `MarkerSize` | **6** | pt |
| `FontSize` | **10**（依系统/区域设置） | 轴/文字 |
| `ColorOrder` | 7 色（R2014b 起，见 §1） | R2025a 浅色主题默认 `"gem"` |
| `Colormap` | `parula`（R2014b 起；之前 jet） | 还有 `sky`（R2023a+）|
| `exportgraphics` | 默认**紧裁切**内容周围只留窄边；`Resolution` 默认 150 dpi；`ContentType` 可选 `vector`/`image`/`auto`（PDF 矢量含嵌入字体）；**R2025a 起支持 `Width`/`Height`/`Units`** | 我们自己在 `knowledge/08` §6.2 实测：v1 exportgraphics 出 891×803 而非 951×817 → 留白要 `print(...,'-dpng','-r300')` |
| `LineStyle` | `-` `--` `:` `-.` `none` | （我们 v12 记过） |

### 4.2 实操推荐（◇ 经验；与 §2/§3 不冲突时可用）
- **先定物理尺寸**：按目标栏宽/版心定 figure（单位 `inches`/`centimeters`），**按最终尺寸定字号线宽**；用 `exportgraphics(..., 'Width', w, 'Height', h, 'Units', 'inches')`（R2025a+）或按最终宽度导出，**避免 LaTeX 再缩放**（缩 2 倍字号减半）。
- **字体**：一个图**全部文字同一个字体**——官方建议英文用 **Arial**（Helvetica 在 Windows/Linux 会被悄悄替换成 Arial）；`fontname(fig, "Arial")`/`set(findall(fig,'-property','FontName'),...)` 统一；`text()`/`xline` 注释也要覆盖。中文按学校/期刊：宋体或黑体（不要混用）。
- **字号**：轴标题 9–10.5 pt（中文高校论文常用 9–10.5 pt 或五号 10.5 pt，最小七号 7 pt）；刻度、图例 8–9 pt；**全图 ≤3 种字号**。
- **线宽**：数据线 1.2–1.5 pt；轴/框 0.75–1 pt；网格 0.25–0.5 pt 浅灰点线（我们 v53 实测网格从 0.83→0.40 pt 分数更高，与经验一致）。**中线/辅助线有层级**：数据 > 坐标轴/框 > 网格/参考线。
- **标记**：`MarkerSize` 6–8；空心/实心 + 形状区分，不只靠颜色；密集曲线用不同线型（`--` `:` `-.`）区分。
- **刻度**：朝内（`TickDir 'in'`）；主刻度 4–8 个为宜；不要角标 `×10^4` 与刻度打架（`ax.YAxis.Exponent = 0`）；文字旋转只在类目名长时用。
- **边框**：`box on` 封闭框（多数期刊/学位论文）；但部分学校模板（如中国石油大学（华东））明确要求「曲线图无外边框」——**以投稿/学校指南为准**（冲突见 §7）。
- **图例**：不加边框、不遮数据；多面板用共享图例（`Legend.Layout.Tile`）。
- **多面板**：`tiledlayout` 替代 `subplot`；`TileSpacing='compact'`、`Padding='compact'` 起步再调；面板标题短、不加粗，**面板字母（A/B/C）加粗**；(a)(b)(c) 位置一致；各面板字体、线宽、marker 一致。
- **颜色**：≤6 色；色盲友好首选 **Okabe–Ito**（◇ 指南给出对比度排序：蓝 `[0 114 178]`、朱红 `[213 94 0]`、蓝绿 `[0 158 115]`、红紫 `[204 121 167]`、黑、橙 `[230 159 0]`、天蓝 `[86 180 233]` 除以 255）；MATLAB 自带默认前两色也还行（蓝/橙），**红绿配对是雷区**；连续量 `parula`/`sky`/`gray`，**不用 jet/hsv**；灰度打印仍能区分（加 marker/线型）。
- **导出**：矢量 PDF（字体嵌入）给论文；位图 PNG 300 dpi 审稿用 / 线图 1000–1200 dpi；EPS 无透明（FaceAlpha 区域会变实心）；重图（大散点/pcolor）矢量会数 MB，可单面板栅格化。
- **复现**：存 `.m` 脚本、数据、`rng` 种子；不手动拖拽。

### 4.3 我们项目自己的实测对应（v58 口径，供校验）
- 画布对齐参考 PNG 像素（我们 166/168 张差 1–2 px 导致输出被 resize 扣分）→ 与「按最终尺寸发图」同理（v46）。
- 字体统一（全图同一字族）→ 我们因逐行读 PDF 字体没做，属已知差距。
- 网格 0.28 pt 点线（原始 PDF）比 MATLAB 默认 0.83 pt 更接近参考 → 与 §4.2 建议一致（v53）。

---

## 5. Origin 常用参数与设定（官方 + 经验）

### 5.1 官方事实（★）
- **Preferences: Graph Options** 控制全局默认：轴（线粗、轴色、刻度方向/主次刻度长短、网格线主次样式、刻度标签重叠是否旋转、图层框、轴端箭头、X 轴 rescale 边距 %）、字体（全部对象统一字体 / 刻度标签、轴标题、图例、数据标签、图层标题、页标题、文本对象、参考线标签分别设字体与粗体）、Layout（图尺寸、Fix Scale Factor = 1、图层间距 %、页边距 %：**默认 3%** + 顶部额外边距）、图例（位置、单条是否显示、单块图例外置、超宽换行 %、方向、边框）、Graph Name、Plot（全局 Symbol Size / Line Width / Pattern Border Width）。见 `docs.originlab.com/origin-help/graph-options-set-graph-default/`。
- **Origin 2025b 默认外观变化**（FAQ-1219）：更宽图页、更小边距、字号变、出现图层框、轴变粗、重叠刻度自动 45° 旋转 → 恢复经典：Reset → **Reset All to Classic**（或 Clear All 交给默认主题与模板；系统变量 `@GGO` 控制哪些模板受影响：0 无 / 1 系统 / 2 用户 / 4 应用 / 8 扩展）。
- **主题**：Theme Organizer 全局套风格；Graph Options 改动优先级高于系统默认主题，只作用于系统内置模板，不改用户模板。 → **自己做一套 `.oth` 主题 + `.otp` 模板**才是最稳的「不像默认」做法。
- **字体**：`layer.axis.label.font = font(arial)` 之类 LabTalk 可设；标注对象字体默认跟随主题。
- **轴/线默认值**（Origin 手册示例页）：轴 Thickness 常见 1.5 pt、主刻度长 8；Plot Details → Line 宽度、Symbol Size（pt）；Symbol 大小支持按列映射（Symbol Size 绑定列）。
- **颜色**：Color Manager 支持导入调色板（.xml/.soc/.aco/.act/.ase/.plt/.pal），列表可分 Undefined/Sequential/Diverging/Qualitative；内置很多色板（Theme Organizer 里选）。
- **颜色区分**：Colors 面板中「Symbol 颜色」与「线条」可分开设，默认自动跟随。

### 5.2 实操推荐（◇ 经验/中文期刊习惯）
- 中文期刊常见要求（《低碳化学与化工》示例）：用 **Origin** 制作；**封闭图**；线条宽度 **1 磅**；数据点符号 **8 磅**；刻度朝内；去掉无数字对应的刻度；**不用背景网格线**；图例**无外框**；坐标标题「物理量（空格）/单位」；物理量符号斜体、单位正体。
- 数值大时用指数（`10²`、`10⁻²` 上标形式）而不是 e 记法。
- 多面板拼图：各面板字体、线宽、图例、轴范围一致；导出用 **Ctrl+J 复制页面**粘贴进 Word 为可编辑矢量（中文期刊推荐），或 `expGraph` 导 PDF/PNG。
- 字体不随图缩放：FAQ-152 —— 用 Fix font size（Size 页 Scale Elements 里 Fixed Factor = 1）锁定，改尺寸/合并图字号不被改。

---

## 6. 「避免 AI 味儿」的可操作清单（从权威规范反推）

**视觉「AI 味」常见来源（对照上面标准）**
1. 默认样式不改：MATLAB 0.5 pt 线 + 10 pt 字缩成 4.7 pt；Origin 2025b 宽页 + 图层框 + 45° 刻度。
2. 过度装饰：3D 柱、渐变、阴影、纹理背景、发光、过多颜色 —— Tufte「chartjunk」/ 数据墨水比低（Westlake You Lab 指南第 10–11 条）。
3. 不统一：同图多字体多字号、线宽随意、面板大小不一、子图标签位置乱。
4. 颜色只靠色相区分（灰度/色盲不可读）；背景网格太黑抢数据。
5. 图内文字缺单位、缺 n、图题与正文不符、乱码/拼写错误（Westlake：「必须仔细校对拼写」）。
6. 尺寸不是最终尺寸，拉进 Word/LaTeX 被缩放，字号线宽全乱。

**照着权威做（出图前检查 12 条）**
1. 先定最终物理宽高（栏宽）→ 再定字号/线宽（§2/§4.2）。
2. 英文 Arial（统一全图）；中文按学校/期刊（宋体/黑体）。
3. 字号层级 ≤3 种；最小 6–8 pt（图标 9–10.5 pt 或五号）。
4. 数据线 1.0–1.5 pt；轴 0.75–1 pt；网格 0.25–0.5 pt 浅灰或不要网格。
5. 刻度朝内；框闭合或按模板；主刻度 4–8 个。
6. ≤6 色；色盲友好（Okabe–Ito）或默认安全蓝橙；按概念固定色；连续量用顺序色图，不用 jet/hsv。
7. 灰度下可分辨（marker/线型）。
8. 轴标签「量/单位」：`量名称 / 单位` 或 `c_B/(mol/L)`；纵轴自下而上。
9. 图例无框、不挡数据、含义完备一致。
10. 多面板对齐、(a)(b)(c) 位置一致、字体线宽一致。
11. 导出矢量 PDF/EPS（字体嵌入）；位图 300–1200 dpi 按类型；导出尺寸 = 最终尺寸（别被 tight 裁或二次缩放）。
12. 复现：脚本 + 数据 + 种子。

---

## 7. 规范之间有冲突的地方（别一刀切）

| 冲突点 | 一方 | 另一方 | 怎么选 |
|---|---|---|---|
| 曲线图有无外边框 | 中文期刊示例：**封闭图**；多数国际期刊 box on 常见 | 中国石油大学（华东）学位论文模板：「绘制的曲线图**无外边框**，无底色，无网格线」 | 以**投稿期刊/学校最新指南**为准；无规定时默认封闭框 |
| 网格 | 多数学位论文模板：**不要网格**；Westlake：若用，细淡浅灰 | 我们仿制任务要还原原图（含网格） | 正式论文按模板；仿制按原图 |
| 英文/数字字体 | 中文高校：**Times New Roman**（与正文一致） | 国际期刊 Nature/Elsevier：**无衬线** Arial/Helvetica | 中文投稿看学校/期刊；英文投稿用 Arial/Helvetica |
| 字号下限 | Elsevier 7 pt（上下标 6 pt）；AIP ≥8 pt | 中文高校 9–10.5 pt / 五号、最小七号 | 取更严的；缩小后实际印刷尺寸达标 |
| Origin 默认外观 | 2025b 新默认（宽页+层框+粗轴） | 旧版「经典」外观被很多人当作「规范」 | 用 Graph Options 或自建模板锁定一种，不要每次重调 |

---

## 8. 博士生与卓越工程师怎么用这两个软件（公开资料能查到的）

- **博士生（学位论文/期刊）**：公开的高校格式要求把它写成硬数字。例：
  - 清华大学深圳国际研究生院研究生学位论文规范（2023-12 文件摘要）：图号与图题置于图下方居中，图序与图题间空一个汉字宽；**图中标注文字宜 9~10.5 pt**，全文一致；坐标轴题名、词组、描述性词语须中文；多序列宜用不同形状、线型、填充图案区分，**尽量避免仅靠颜色区分**；分图 (a)(b)(c) 并须有分图题；图紧置首次引用的文字之后。
  - 中国石油大学（华东）学位论文模板：图按章编号「图1-1」；图题中英对照；图中文字五号宋体、最小不小于七号字、同图字号统一；刻度朝内；坐标轴黑色实线 1 磅；多线用彩色或不同标记得加图例且图例无边框；单线黑色实线 1 磅。
  - 期刊（非学位论文）：英文按 §2 的 Nature/Elsevier 数字；矢量 PDF/EPS + 嵌入字体。
  - 做法归纳：**套学校模板（字号/编号/字体）→ 再按期刊要求调尺寸/导出**；用脚本/主题保证「全篇一致」；论文里所有图同一套字体线宽色板（实验室统一 `.m` 模板或 Origin `.otp`/`.oth`）。
- **卓越工程师（工程类硕博士，以实践成果申请学位）**：
  - 中国科学技术大学卓越工程师学院 2025 年《工程类专业学位研究生实践成果申请学位管理办法（试行）》（院字〔2025〕15 号，2025-12-02）：实践成果形式含**重大装备研制、仪器设备开发、其他硬件产品、软件产品研发、设计方案应用、技术标准制定**等；须提交《实践成果验收报告》+ 核心技术报告。
  - 哈尔滨工程大学国家卓越工程师学院、同济大学 2025 年《工程类硕博士实践成果申请学位指南（试行）》：以实践成果（重大装备、仪器设备、软件产品、设计方案、技术标准等）申请学位，评价强调**工程性、创新性、实践性、应用性**；技术报告作为实践成果的书面表达。
  - **没有查到**官方「卓越工程师专用绘图标准」；他们同样受 **GB/T 7713.2—2022 + CY/T 171—2019 + 学校格式 + 行业标准**约束：
    - 电气原理图 → **GB/T 4728（等同 IEC 60617）** 图形符号；
    - 机械图样/工程图 → **GB/T 4457.4—2002**（粗:细 = 2:1，线宽系列 0.13…2 mm）；
    - 数据曲线图 → 与博士生相同（刻度、单位、图例、字号）；
    - 工程实践类图表更强调「可展示、可验证、可复现」：数据来源、测量条件（单位、误差、n）、实物照片带比例尺。
  - 做法归纳：**工程图走 CAD/国标符号；数据图走 MATLAB/Origin 按 GB＋学校模板；两者不要混用同一套视觉语言**（工程图黑白线条层级 2:1，数据图彩色/多编码）。

---

## 9. 对我方工具（auto_redraw / paper_figure_matlab / paper_figure_origin）的改进要点（待办，未改代码）

1. **默认模板应「出版就绪」而非软件默认**：MATLAB `paper_figure_matlab.py` 默认 `LineWidth` 从 0.5 提到 1.2–1.5、`FontSize` 按最终宽度算（至少 8 pt）、`box on`、`TickDir in`、Arial；Origin 默认 `Graph Options` 恢复经典或自建主题，关闭图层框、轴线 0.75–1 pt、刻度朝内。
2. **导出尺寸 = 最终尺寸**：MATLAB R2025a+ 用 `exportgraphics(..., 'Width', w, 'Height', h, 'Units','inches')`；旧版或要保留白边用 `print -dpng -r300`；Origin 用 `Fix Scale Factor = 1` 并 `expGraph` 指定尺寸。
3. **色盲友好色板**：Okabe–Ito（值见 §4.2）+ 灰度检查；连续量 parula/sky/gray。
4. **多面板**：`tiledlayout` + `TileSpacing='compact'`，统一 legend 外置；(a)(b)(c) 加粗 8 pt 左上。
5. **规则检查器**：出图后自检「字号 ≥8、线宽 ≥1、≤6 色、有单位、有 n/误差说明、图题格式、字体统一」。

---

## 10. 来源清单（2026-12-24 查阅）

**官方**
- OriginLab FAQ-1219「Why does my graph look very different in Origin 2025b」：https://docs.originlab.com/quick-help/why-graph-looks-different-in-2025b/
- OriginLab「Graph Options dialog to set graph default」：https://docs.originlab.com/origin-help/graph-options-set-graph-default/
- OriginLab「Customize-PlotColor / 颜色管理器」：https://docs.originlab.com/user-guide/customizing-graphs/zh/
- OriginLab Quick Help FAQ-152（改尺寸时锁字号）：https://docs.originlab.com/quick-help/change-size-of-textlabels/
- OriginLab LabTalk Layer.Axis.Label：https://docs.originlab.com/labtalk/ref/layer-axis-label-obj/
- OriginLab PD-Dialog-Line-Tab / Sym-Tab：https://docs.originlab.com/origin-help/pd-dialog-line-tab/ 、 https://docs.originlab.com/origin-help/pd-dialog-sym-tab/
- Origin 10_GraphAxes.pdf（轴与刻度手册）：https://www.originlab.com/pdfs/10_GraphAxes.pdf
- MathWorks exportgraphics 文档：https://www.mathworks.com/help/matlab/ref/exportgraphics.html （本机直取 403，内容来自搜索摘要与 es/kr 多语言页）
- MathWorks 白皮书「Rainbow Color Map Critiques」(Steve Eddins)：https://uk.mathworks.com/content/dam/mathworks/tag-team/Objects/r/81137_92238v00_RainbowColorMap_57312.pdf
- MathWorks MATLAB Answers 157762（R2014b 新 ColorOrder）：https://kr.mathworks.com/matlabcentral/answers/157762
- MathWorks 默认颜色 RGB/hex：https://www.mathworks.com/help/releases/r2024a/pdf_doc/matlab/matlab_ref_zh_CN.pdf （搜索摘要）

**标准/政策**
- Elsevier「Artwork sizing」：https://www.elsevier.com/en-gb/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing
- 国家标准全文公开系统（GB/T 7714 检索结果：2025 现行、2015 废止）：https://openstd.samr.gov.cn/bzgk/std/std_list?p.p1=0&p.p2=GBT+7714&p.p90=circulation_date&p.p91=desc
- 全国标准信息公共服务平台 GB/T 7714-2025 详情：https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=4507EFE13D37CB6AE06397BE0A0A601F
- CY/T 171—2019 原文（中国科学技术期刊编辑学会公开 PDF，搜索摘要引 6.5/6.12）：http://www.cujs.org.cn/upload/gxqk/6046f098680d0.pdf
- GB/T 7713.2—2022 摘要（微信公众号「重磅新国标」、清华 PDF）：http://mp.weixin.qq.com/s?__biz=MzI3OTU3MTg0Mw==&mid=2247508778&idx=2&sn=17734a36001479ecf89680c46fa3f606
- GB/T 4457.4—2002 图线（教材/标准正文摘要）：https://ebook.chinabuilding.com.cn/zbooklib/bookpdf/probation?SiteID=1&bookID=128161
- GB/T 4728.2—2018 / .4—2018 图形符号：std.samr.gov.cn 详情页（搜索摘要）

**期刊/高校/实验室/社区**（◇/○，经验性）
- Nature Final artwork 指南：https://www.nature.com/documents/Final_guide_to_authors.pdf （本机 web_fetch 不支持 PDF 类型，内容来自搜索摘要）
- Nature Manuscript Checklist：https://pmc.ncbi.nlm.nih.gov:443/articles/instance/3084180/bin/NIHMS276130-supplement-5.pdf
- Springer / Springer Nature 投稿指南（Artwork and Illustrations Guidelines）：https://rd.springer.com/journal/11109/submission-guidelines 等（搜索摘要）
- 中国石油大学（华东）学位论文模板（图要求）：https://gs.upc.edu.cn/_upload/article/files/c4/f7/511c1e56454cb7e592ec246f500b/48a190dc-008c-4a13-87b6-312a999ae5c3.docx
- 清华大学深圳国际研究生院学位论文规范 PDF：http://www.dhs.tsinghua.edu.cn/wp-content/uploads/2023/12/2024031107044595.pdf
- 西湖大学 You Lab《科研作图指南》：https://you.lab.westlake.edu.cn/info/1139/1158.htm
- 《低碳化学与化工》图、表、公式要求：https://cbimg.cnki.net/Editor/2023/0329/trqh/e02087c6-4454-4f72-bc9e-e438a2b95246.docx
- AIP JASA「Preparation of Graphics for Publications with Matlab」：https://pubs.aip.org/DocumentLibrary/files/publications/jasa/figures.pdf （403，仅摘要）
- hanlulong/matlab-plot-skill 指南（社区）：https://raw.githubusercontent.com/hanlulong/matlab-plot-skill/refs/heads/main/matlab-plot-skill/references/matlab_figure_guidelines.md
- 中国科学技术大学卓越工程师学院 2025 办法：https://see.ustc.edu.cn/_upload/article/files/33/7e/95a699f84b5f96c25be785948dff/1edad3d0-7fe4-4e47-9311-ea4fb7f94dcc.pdf
- 哈尔滨工程大学国家卓越工程师学院 2025 细则：https://yjsy.hrbeu.edu.cn/_upload/article/files/2c/e4/82b143fb43d9890d12c838946840/ee4f29fd-b18c-41d7-b087-164b913f85c1.pdf
- 同济大学工程类硕博士实践成果申请学位指南（2025）：https://gs.tongji.edu.cn/info/1094/4099.htm
- Tufte「数据墨水比 / chartjunk」概念见 You Lab 指南 §10–11（转述）

> 未能取到全文而只用了搜索摘要的：AIP JASA PDF（403）、Nature Final guide PDF（工具不支持 PDF）、Elsevier 已是全文抓取、OriginLab/Springer 已抓取或摘要。凡只摘要的条目，本文件未写其未在摘要中出现的数字。
