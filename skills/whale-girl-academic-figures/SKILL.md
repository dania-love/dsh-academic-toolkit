---
name: whale-girl-academic-figures
description: 学术论文/科研数据图：运行环境提供 MATLAB R2025b 或 Origin 2026 接口时，无特殊命令默认优先它们出图（按 knowledge/08 的选型表：精确校准/多面板/热图箱线直方走 MATLAB；Origin 版式/工程文件/模板走 Origin）；用户明确点名 matplotlib/Python、软件不可用或未接入时回落 paper_figure.py。按数据类型选图型（趋势/比较/分布/构成/关系），强制坐标轴量纲、误差棒、样本量、色盲友好配色与 300 dpi 输出，要求原始数据落盘且图可由脚本复现；配套 knowledge/08-Origin-MATLAB-学术绘图通法与原理.md 与 skills/origin-matlab-figure-craft/SKILL.md。
---

# 学术成图规范（数据图 + 示意图）

> **权威规范与「去 AI 味」**：见 `通用学术插件包/knowledge/11-MATLAB与Origin学术制图权威规范学习.md`（2026-12-24 广查：MATLAB/Origin 默认参数、Elsevier/Nature 数字、GB/T 7713.2、CY/T 171、博士/卓越工程师做法）。
>
> **引擎优先级（环境决定）**：本包不内置 MATLAB/Origin；如果运行环境已安装并接入它们（自带桥接脚本且可调用），科研/学术成图在用户无特殊命令时默认优先 **MATLAB R2025b** 或 **Origin 2026**（走本 skill + `knowledge/08` + `skills/origin-matlab-figure-craft/SKILL.md` 的选型表）；未安装、未接入或调用失败时回落 `scripts/paper_figure.py`（matplotlib）并在交付中写明原因：
> - **MATLAB**（首选，需已安装 + 可执行文件路径可由 `MATLAB_EXE` 或 `--matlab` 指定；Windows `-batch` 可用）：精确校准、多面板 `--spec`、误差棒、热图/箱线/直方/面积/针图、对数轴 —— `MATLAB使用/paper_figure_matlab.py`（参数见其 README；`--style acad|default|origin`、`--venue`/`--layout` 等）。
> - **Origin**：要 Origin 默认版式/模板/工程文件、或用户点名 Origin —— `origin使用/paper_figure_origin.py`（COM；需带 `pywin32` 的 Python，可用 `WIN32_PY` 指定；图例多行用 `||`）。
> - **只在以下情况才回落 matplotlib（`paper_figure.py`）**：① 用户明确点名 matplotlib/Python；② MATLAB 与 Origin 都不可用/未接入；③ 只需一张极简占位图。回落时在交付里写明「因 X 用 matplotlib」。
> - 旧文本里的 `origin_style.py` / `origin_style` 是 matplotlib 仿 Origin 版式，**不是 Origin 本体**，不能再说「默认用它」。

## 运行环境（Python 路线）

- Python 3.10+，需 `numpy`、`matplotlib`、`Pillow`（`paper_figure.py`）或 `python-docx`（`paper_docx.py`）。缺包就装到当前环境（或用 `PAPER_FIGURE_PYDEPS` 指向一个额外的包目录）。
- 中文字体 `plt.rcParams['font.sans-serif']=['Microsoft YaHei','SimHei']`，负号 `axes.unicode_minus=False`，输出 dpi=300；缺字体时用 `--font` 指定本机可用字体。
- MATLAB / Origin 路线另见 `MATLAB使用/README.md`、`origin使用/README.md`；作者环境里的额外库/字体位置不需要复刻，按本机实际情况配置即可。

## 一、先定图型（选错图型比画得丑更致命）

| 数据关系 | 图型 | 禁用 |
|---|---|---|
| 随时间/自变量变化 | 折线图（点 ≤3 时可加标记） | 用柱状图表示连续过程 |
| 类别间比较 | 柱状图（横向柱 = 类别名长） | 三维柱、饼图看趋势 |
| 分布 | 箱线图 / 直方图 / 散点+抖动 | 只有均值的柱状 |
| 构成 | 堆叠柱（占比明确时可用环图） | 饼图超过 5 块 |
| 两变量关系 | 散点 + 拟合线 + R² | 双 Y 轴（易误导） |
| 分解耗时 | 堆叠柱（横向）或分段折线 | 只画总和 |
| 系统结构 | 分层框图（Pillow 正交连线） | 斜线、花哨箭头 |

## 二、硬性规范

1. **坐标轴必须有量与单位**：`时延 / ms`、`内存 / MB`，不要写"时间"了事。
2. **样本量要标**：图注或图内写 `n=3`、误差棒含义（SD 或 SEM）。
3. **误差棒**：多次测量必给；单次测量在图注里写明"单次采样"。
4. **配色**：色盲友好（Okabe–Ito 调色板）；同一变量全文同色；不超过 6 色。
5. **字号**：图中文字 ≥8 pt（缩放后仍可读），中文用微软雅黑/宋体，英文用 Times。
6. **导出**：PNG 300 dpi 或 PDF/SVG 矢量；宽度按版心（单栏 8 cm，双栏 16 cm）。
7. **编号与引用**：`图 1`、`表 1` 连续编号；正文必须"如图 1 所示"，不允许孤图。
8. **可复现**：原始数据落 JSON/CSV，绘图脚本与图一起归档；图注写清数据来源与测量日期。

## 三、图注写法（中文期刊）

```
图 1  系统五层架构
Fig.1  Five-layer architecture of the system
```

数据图图注要含：**测什么、怎么测、n 是多少**：

```
图 3  语音管线时延随文本长度的变化（n=3，误差棒为标准差）
Fig.3  Latency of the voice pipeline vs. text length (n=3, error bars: SD)
```

## 四、Python 实现（示例）

- 数据图：用装有 `numpy` / `matplotlib` / `Pillow` 的 Python；若包装在额外目录，用 `PAPER_FIGURE_PYDEPS` 或 `PYTHONPATH` 指过去。
  ```python
  import matplotlib
  matplotlib.use("Agg")
  import matplotlib.pyplot as plt
  plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
  plt.rcParams["axes.unicode_minus"] = False
  ```
- 示意图：Pillow + 系统中文字体（Windows 可用 `msyh.ttc`；其它系统用 `--font` 或脚本里的字体回退），正交连线（水平/垂直），线贴边框。
- 输出目录与论文同级 `figs/`；文件名 `fig<序号>-<短名>.png`。

## 五、出图前自检

- [ ] 图型与数据关系匹配
- [ ] 轴标签带单位；刻度从 0 或明确断轴
- [ ] 有 n、有误差棒说明
- [ ] 颜色在灰度打印下仍可区分（或加纹理/标记）
- [ ] 300 dpi，缩到版心宽度后字号仍 ≥8 pt
- [ ] 图注中英对照，正文有引用
- [ ] 原始数据与脚本已归档，能一键重画

## 默认形式：有 MATLAB / Origin 接口时优先它们，否则回落 `paper_figure.py`

> 适配论文的图先看 `knowledge/08-Origin-MATLAB-学术绘图通法与原理.md`（为什么这样采数据/定坐标/选色彩/选图型、对照·枚举·递进排版、去噪、图内严谨度、少提示词模板）与 `skills/origin-matlab-figure-craft/SKILL.md`（两引擎用法与坑）。

### 选型表（无特殊命令时）

| 场景 | 默认引擎 | 入口 |
|---|---|---|
| 折线/散点/柱/误差棒/箱线/直方/热图/面积/针图；多面板对照/枚举/递进排版；对数轴；需逐项精调字号线宽 | **MATLAB R2025b**（首选） | `MATLAB使用/paper_figure_matlab.py`（`--data`/`--spec`；README 有全参数） |
| 要 Origin 默认版式/模板/工程文件；用户点名 Origin | **Origin 2026** | `origin使用/paper_figure_origin.py`（COM，需带 pywin32 的 Python；用 `WIN32_PY` 或当前解释器） |
| 用户明确点名 matplotlib/Python；或两者不可用（并在交付中写明原因） | 回落 matplotlib | `scripts/paper_figure.py` |

### 快速用法

```bash
# MATLAB（已安装 MATLAB 时；MATLAB_EXE 指向 matlab 可执行文件，或放进 PATH）
python MATLAB使用/paper_figure_matlab.py --data data.csv --x step --y loss,acc --type line \
  --xlabel "Training step" --ylabel "Value" --legend "Loss,Accuracy" \
  --style acad --venue ieee-tran --layout single --outdir out --stem fig_loss --formats pdf,png --dpi 300

# Origin（用户点名或要 Origin 版式；需要带 pywin32 的 Python）
python origin使用/paper_figure_origin.py --csv data.csv --type line --x step --y loss,acc \
  --xlabel "Training step" --ylabel "Value" --legend "\\l(1) Loss||\\l(2) Accuracy" \
  --outdir out --stem fig_loss --formats pdf,png

# 回落路线（无 MATLAB/Origin 或用户点名 matplotlib）
python scripts/paper_figure.py --csv data.csv --venue ieee-tran --type line --formats pdf,png
```

- 两引擎都会留 `<stem>_paper_figure_matlab.m` / `<stem>.matlab.meta.json`（或 `.origin.meta.json`）作可复现证据；交付时把数据 CSV + 脚本 + meta 一起给。
- 实测坑（详见 `knowledge/08` §6 与 `skills/origin-matlab-figure-craft`）：`exportgraphics` 会 tight 裁白边 → 要留白用 `print(fig,'x.png','-dpng','-r300')`；Origin `page.width=12` 会导出 6×5 px 废图（脚本不发送）；图例换行用 `||`；`set %C` 线宽单位 pts×500。
- 需要与参考图逐像素校准 → 走 `knowledge/08` §3 的「像素校准迭代法」（10 轮从 54.78→90.7 的实测）。

## 刻度线与条间距硬规则（2026-12-11 主人定，出图前必过）

### 一、刻度必须等距分布

**默认**：所有坐标轴的主刻度**均匀间距、等值递增**（线性轴 0 / 50 / 100 / 150 …）。

**允许不均匀的唯一条件**（缺一不可）：

1. **刻度取值与采点口径不同**——例如采点是 `10^n`，刻度自然落在 10³/10⁴/10⁵；
2. **且主人明确要求**用这种轴。

**判据（最硬的一条）**：拿尺子量相邻两个主刻度在图上的像素距离，**必须相同（±1 px）**。

| 情况 | 判定 |
| --- | --- |
| 线性轴 0 / 50 / 100 / 150 | ✅ 等距，默认就用这个 |
| 对数轴主刻度 10³ / 10⁴ / 10⁵ / 10⁶ | ✅ 等距（每 decade 一格），但**必须 `minorticks_off()`** |
| 对数轴上标 1 / 2 / 5 / 10 / 20 / 50 / 100 | ❌ **位置不等距，禁止** |
| 对数轴保留次刻度（2,3,4…9） | ❌ 天然不等距，**一律关掉** |

> 2026-12-11 实例：图 5 曾在对数轴上标 `1 2 5 10 20 50 100 200`，位置不等距被主人退回；
> 改成线性轴 + `0 50 100 150 200 250` 等距刻度后通过。

### 二、条形/柱状图：条间留白 + 字符不许切边、重合

| 项 | 要求 |
| --- | --- |
| 组内两条中心距 | **≥ 条高 × 1.4**。例：`h=0.26` → 偏移 `±0.19`（中心距 0.38、间隙 0.12） |
| 相邻组的间隙 | ≥ 一整个条高 |
| 数值标注位置 | 条端外留 **≥ 4 个数据单位**，并设 `clip_on=False` |
| **禁止** | 两个条之间塞任何文字（必被夹住，2026-12-11 图 5 的「0」就被上下两条夹过） |
| **禁止** | 标签被图框、坐标轴或相邻元素切掉；多面板时 y 轴标签挤进另一个面板 |

**自检**：把图缩到 **8 cm 宽**看一遍 —— 任何文字重叠、切边、贴边即不通过。

### 三、出图前的两条快检

```
□ 相邻主刻度的像素间距是否相同（±1 px）？
□ 缩到 8 cm 宽，有没有文字被夹、被切、贴边？
```

两条任一不过，不许进论文。

### 四、数据跨度 ≥20 倍时：用断轴，不要用对数轴（2026-12-11 主人定）

**判据**：最大 / 最小 ≥ 20 倍，且**中间量级没有数据点** → 断轴是唯一能同时满足「刻度等距」与「小值可辨」的画法。

**构造步骤**（横向条形图）：

1. 两个子轴 `sharey=True`，`width_ratios` 按各段承载的数据量分配（本例左段 5 个量级 → `3.1 : 1.0`）；
2. **两段各自设等距刻度**：本例左段 `0–20 步长 5`、右段 `180–210 步长 10`；
3. 隐藏 `axL` 的 right spine、`axR` 的 left spine，并 `axR.tick_params(left=False, labelleft=False)`；
4. **断轴斜杠只画在底部轴线**——画在顶部会多出一对没用的斜杠（2026-12-11 踩过）；
5. **段间距要给够**：`wspace` 太小会让左段末刻度与右段首刻度挤成一个数字（「20」+「180」→「20180」）；
6. **图宽由内容定**——挤了就加宽，**不要缩字号**。

> 实例：六项空转的基线 2~200（100 倍跨度）。对数轴违反「刻度等距」被退回；纯线性轴小值不可见；最终断轴定稿：左段 0–20 步长 5、右段 180–210 步长 10。

## 绘图软件怎么选（2026-12-11 强化学习）

> 底稿：`D:\工程蓝图与概览\学术写作强化-20261211.md`

| 软件 | 适用 | 优势 | 环境要求 |
| --- | --- | --- | --- |
| **MATLAB R2025b** | 精确校准/多面板/误差棒/热图箱线直方/对数轴 | 脚本化、`--spec` 多面板、矢量导出、可复现 | 自行安装并授权；用 `MATLAB_EXE`/`--matlab` 指定（`MATLAB使用/paper_figure_matlab.py`） |
| **Origin 2026** | 通用科研数据图/Origin 版式/模板/工程文件 | 导入 / 作图 / 分析一体，点选式，批量操作 | 自行安装并授权；需带 pywin32 的 Python（`origin使用/paper_figure_origin.py`） |
| **GraphPad Prism** | 生物医学 / 药学 / 生命科学 | 统计与绘图结合紧密：t 检验 / ANOVA / 回归 / 生存分析 | 自行安装（本包不包含） |
| **Python Matplotlib + Seaborn** | 任何领域，需可复现 | 免费、可编程、**脚本能重跑出同一张图**、精确控制 | 安装 numpy/matplotlib/Pillow 即可 |

**取舍判据**：

1. **论文必须能重跑出同一张图** → 若环境已接入 MATLAB/Origin，优先它们（MATLAB 留 `.m` + meta；Origin 版式用 COM）；两者都不可用或用户点名 Python 时才用 Matplotlib（`paper_figure.py`）
2. 生医方向要「统计分析 + 图」一体、且有授权 → Prism
3. Origin 版式/模板/工程文件/交互式精修 → Origin 2026

**⚠️ 一个必须说清的事实**：`origin_style.py` 之类的脚本出的是 **Origin 风格**（matplotlib 仿版式），**不是 Origin 导出**——要说"用 Origin 做的"，必须走 `origin使用/paper_figure_origin.py`（Origin COM）并在 meta 里记录引擎；仿版式脚本永远只能称仿版式。

**可复现的最低要求**：图旁边必须有同目录 CSV + 出图脚本路径 + 命令行，三样齐了才算这张图能重跑。

## 论文示意图硬规则（2026-12-07）

流程图、框架图、原理图、数据流图都必须满足以下五条，任一不满足就不算出图：

1. **颜色有语义**：同一填充色只能对应同一类对象（如蓝=数据/账本、绿=执行/修改、橙=检查/交付、灰=输入/候选）；换色必须在图注或图内图例说明依据，禁止为了好看乱上色。
2. **箭头指向唯一且居中**：一条箭头只指向一个框，箭头落在目标框边的正中；禁止四箭头分叉指向三框、禁止多个箭头挤在同一目标上。
3. **文字完全包裹**：框内文字必须在框内换行/缩小字号，禁止任何字符越过边框；放不下就改框尺寸或改短文案。
4. **拐角圆角连续**：有拐角的连接线是连续线，拐角处用 2–4 pt 小圆角过渡，箭头只保留在最终指向端，禁止在拐角处放箭头。
5. **箭头与框留隙**：箭头尖端与目标框边留 3–5 pt 空隙，不得与边框重合或压进框内；起始端贴源框边，不穿框。
6. **箭头形态**：箭头必须有线身 + 小三角头（形如 `→`），头部长度约 0.12–0.16 cm、宽约 0.08–0.10 cm；禁止“一点点线 + 巨大三角”或细线直接接大三角。
7. **连线不得穿框**：与某框无关的线一律不得擦、切、重叠或穿过该内容框；有关联时必须是“源框边 → 目标框边”的 `→ 框` 关系，线走在框外通道，必要时绕行。

自检时逐图看：颜色是否有说明、每个目标框是否只有一个居中箭头、文字是否溢出、拐角是否圆滑、箭头是否离框有缝。

### Word 落版规则（2026-12-07）

- 图片一律用**上下型环绕**（Word `wdWrapTopBottom = 4`），不要用默认嵌入型、四周型或紧密型；
- 图片独占一个段落，图片前留一个空段，图注紧接图片后；不要在同一段正文里插图，避免上下文字被浮动对象切断；
- 图片宽度按版心收（A4 单栏约 15.2 cm），图注仍用正文样式，图内不放图题。

### 交付规范

1. 图 + CSV 一起给，不许只给 PNG；
2. 图题按 `图 N 说明` 写在图下方（论文），或按报告要求；
3. 坐标轴必须有量纲；多序列必须有图例；误差棒有则标样本量；
4. **无特殊命令时默认分配 MATLAB 或 Origin 出图**（选型表）；用哪条路线就在 meta 里记引擎：MATLAB 留 `*.matlab.meta.json`，Origin 留 `*.origin.meta.json`；不要用 `origin_style.py` 冒充 Origin 导出。只有用户点名 matplotlib 或两引擎不可用时才回落 `paper_figure.py`，并在交付里写明原因。
