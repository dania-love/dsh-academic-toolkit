# 08 · Origin / MATLAB 学术绘图通法与原理


> **路径迁移说明（2026-12-24）**：本文中出现的 `E:\academic-corpus\...` 多为实验期间的历史路径。主人 2026-12-24 确认：E 盘该目录只删除 `_scratch`、`_work`、`pdf`、`安装的东西` 四个子目录；`论文材料PDF版`、`论文材料Word版`（各 995 篇）保留作后续训练语料，`通用学术插件包` 备份镜像保留。因此文中指向 `_work/...`、`安装的东西/...`、`pdf/...` 的路径删除后不再可用（对应材料已迁到 D，见下），指向 `论文材料PDF版`/`论文材料Word版` 的路径仍有效。D 盘全局位置：**`D:\dsh-local\data\academic\`**（proficiency 数据集/交付/deliverables/geom26/best168/FINAL、learn 学习源、probe_smoke、corpus-meta）、**`D:\dsh-local\tools\pylibs`**（PyMuPDF 等 Python 库）、**`D:\dsh-local\tools\academic\`**（drawio/inkscape/graphviz/texmf）。查实验数字可看包内 `knowledge/09` 或 `D:\dsh-local\data\academic\proficiency\FINAL-熟练度实验收口.md`。


> **2026-12-24 主人定（默认路线）**：无特殊命令时，科研/学术成图默认分配 **MATLAB R2025b** 或 **Origin 2026** 出图（引擎入口：`MATLAB使用/paper_figure_matlab.py`、`origin使用/paper_figure_origin.py`，均在 `D:\dsh-local\skills\通用学术插件包\`）；matplotlib 只在用户点名或两引擎不可用时回落。技能调度插件的 `academic` 域与 `whale-girl-academic-figures` / `origin-matlab-figure-craft` 两本 skill 已写入同一规则（全局生效，所有车道）。


> 稿别：熟练度实验 · 知识产物草稿（待并入 `通用学术插件包/knowledge/`，本稿不在包内）
> 写成时间：2026-12-23 · 素材：`_work/proficiency/`（dataset / experiments / figure_similarity.py / sim_metrics_v2.py）、两份引擎 README、`specs/figure_rules.json`
> 证据标签（沿用包内 `figure_rules.json` 的 `evidence_type`）：
> **实测**＝本机跑出来或可点回源文件；**规范**＝包内规则、外部标准或官方文档；**经验**＝推论、行内做法，未经本语料统计验证。
> 数字一律带出处（文件 + 字段/脚本）；没标「实测」的内容请当经验读，不要当结论引。

---

## 0. 先说结论（TL;DR）

1. **图的本质是论证，不是装饰。** 画之前先回答：这张图要让读者得出什么结论？支撑它的数据、统计量、参照线在哪？答不上来就是还没到画图那一步。
2. **精确来自校准，不来自模板。** 同一张 5G Evolution Figure 20，MATLAB 默认模板首版 composite 只有 54.78，经 10 轮「实测像素 → 改参数 → 再量」才到 90.7；期间改的是 ylim（62→65）、线宽（1.5→1.9）、字号、图例框位置和色板（`experiments/fig20_5gev/sim_v1.json` … `sim_v10.json`，`repro_fig20_matlab*.m`）。
3. **数据是保真上限。** Figure 20 的四条曲线是从论文 PDF 矢量路径反演出来的（158 点/条，`curve_meta.json`），没有这个数据无论怎么调样式都画不出原图的形状；反过来，反演数据只用于「仿制度量」，绝不能冒充实验原始数据。
4. **度量要防骗分。** 整图灰度 SSIM 会把空白图判出 0.93（`figure_similarity.py` 自验样本实测 0.9306）；v2 改成墨区 SSIM + 边缘 F1 + 墨量覆盖 + 非白配色 + 外接框 IoU 五项加权，空白图降到 0.1342。即使如此，composite 也只是工程代理指标，不等同人眼，也不能跨图比较。
5. **两个引擎怎么选**：要精确校准、多面板 spec、误差棒、热图/箱线/直方 → MATLAB 引擎（`MATLAB使用/paper_figure_matlab.py`）；要 Origin 版式/工程文件/模板生态 → Origin 引擎（`origin使用/paper_figure_origin.py`，COM + LabTalk 已实测子集）；只要常见数据图且要全参数可复现、无商业软件依赖 → `scripts/paper_figure.py`（matplotlib）。

---

## 1. 为什么数据要这样采（数据来源与采样）

> 本节除标注「实测」的句子外，属于**规范/经验**层的绘图通则；`specs/figure_rules.json` 的 `err.*`、`must.*` 是包内已有规则的依据。

### 1.1 先交代数据从哪来

- **三种来源必须分清**：① 本人实验/仿真原始数据；② 公开数据集或论文附表；③ 从已发表图里「反演/读图」得到的数据（digitize）。前两种是研究证据，第三种只能用于复现测量或教学对比，**必须写明「由 PDF 矢量路径/像素读数反演，仅供仿制校验，不代表原始测量」**。
- 包内规则 `must.data_provenance`（`figure_rules.json`）要求图/图注能追溯数据来源；`err.deterministic_simulation` 要求单次确定性仿真可不画误差棒，但图注要写明「仿真/单次」。

### 1.2 fig20 的「数据从哪来」实例（实测）

- 来源：5G Evolution 论文 Figure 20，`ref_clean_index.json` 记 `doc="5G Evolution_ A View on 5G Cellular Technology Beyond 3GPP Release 15.pdf"`、`page=11`、`fig_no="20"`、`caption="Downlink throughput vs. distance from the center."`。
- 提取：`extract_fig20.py` 用 PyMuPDF 的 `page.get_drawings()` 取彩色描边路径，按轴网格像素标定把路径坐标换算到数据坐标。`curve_meta.json` 记录标定：`x_px=[68.55, 259.77] ↔ x_data=[0,100]`，`y_px=[226.4, 88.33] ↔ y_data=[0,60]`。
- 结果：`curve_meta.json` 的 `curves` 为 4 条、每条 `npts=158`；颜色依次为 `[0.0,0.447,0.741]`、`[0.851,0.325,0.098]`、`[0.929,0.694,0.125]`、`[0.494,0.184,0.557]`。
- `data_fig20.csv`（本轮实测）：158 行数据，`x` 从 **-0.011 到 98.306**；四条曲线 `phi_0 / phi_10 / phi_20 / phi_30` 的最小值分别为 **6.090 / 5.563 / 4.650 / 3.058**，最大值都是 **60.688**。
- 教学点：**有数据才能谈保真**。形状被数据锁死，样式只决定「像不像那张图」。若没有矢量路径（只有位图），只能做像素追踪或人工读点，误差上限和口径要另写清楚，不能宣称与矢量反演同级。

### 1.3 重复、误差棒与 n（规范，包内规则）

| 场景 | 该怎么做 | 出处 |
| --- | --- | --- |
| 有重复测量/统计推断 | 必须画误差棒；没有统计就不画、不编造 | `figure_rules.json` `err.when_required` |
| 误差棒定义 | 图注写清：n（每组精确数字）、误差棒是 SD 还是 SEM、中心量是 mean 还是 median | `err.definition_in_caption`、`caption.stats_reporting` |
| 箱线图 | 定义 min/max/center/box/whiskers/percentiles | `err.definition_in_caption` |
| n<3 | 不推导统计量并删除误差棒；技术重复一般不做误差棒 | `err.definition_in_caption` |
| n≤5 | 建议同时画个体点 | `err.definition_in_caption` |
| CSV 误差列约定 | `<y>_sd / _sem / _ci95 / _err` 是对称 ±半宽；`<y>_errlo / _errhi` 是相对 y 的相对误差量（非绝对界） | `err.csv_convention`、`script_contract.error_suffixes` |
| 样本量显示 | 图内小字或图注可查到，如 `n=5` | `err.sample_size_display` |

- 误差棒视觉：cap 约 3pt、线宽约 0.8pt、与数据线同色（`err.visual_style`）。
- **发动机差异（实测）**：MATLAB 引擎 `--error auto` 自动识别 `<y>_sd/_sem/_ci95` 列（README §4 的 spec 里 `series.err` 画误差棒）；Origin 引擎的 `--help` 参数表**没有**误差棒选项（docstring 里的 `--error-col` 是旧文案），复杂误差棒请走 MATLAB 引擎或 Origin GUI。

### 1.4 采样点密度与对数采样（经验）

- **点密度**：曲线需要足够点才平滑可辨；点太稀折线会出现「假拐点」，不能用来声称「有拐点」。fig20 每条 158 个矢量点（实测），这是原图 PDF 节点数，不是「实验采样率」。
- **对数采样**：横轴量跨多个数量级（如误码率测试里的 SNR、频率）时，取对数间隔采样，让每十倍频程内点数相近；再把轴设对数（`--logx`）。若只在个别点测，不要用直线把数量级「补」出来。
- **对数轴适用**：`BLER vs SNR` 这类跨数量级单调量用对数 y 轴，包内规则要求只用 `10^n` 主刻度并关次刻度（`typo.ticks`）；`Matlab 引擎 --logy`、`Origin --logy`（`layer.y.type=2`，README 实测生效）。
- **缺失值**：缺失要显式处理并披露（删除/插补/不连线段），不能静默当 0；Origin README §6 记「col(1)={...} 只接受数值数组，NaN 传字符串会失败」，说明引擎对缺失值支持弱，缺失值请走 MATLAB/matplotlib 或先在数据层处理。

---

## 2. 坐标轴怎么定

### 2.1 量纲、单位、刻度步长（规范）

- 轴标签写「量 / 单位」或「量 (单位)」：`figure_rules.json` `must.axis_labels_units`、`typo.axes_labels_units`。fig20 两个轴原文是 `Distance from center (Km)`、`Throughput (Mbps)`（`repro_fig20_matlab_v10.m`）；「Km」按原图抄录，正式论文建议统一 SI 写法（km）。
- 刻度等距、朝向统一（`typo.ticks`：相邻主刻度像素距离须相同 ±1px——这是包内本机技能的硬规则）；对数轴只标 `10^n`。
- 刻度步长选「好读的数」：1/2/5×10^n 系，不与数据点争位置；不要出现 0.37 步进。

### 2.2 轴范围与上限取整（含 fig20 ylim 65 实测）

- 规则（经验 + 包内 `chart.category_bar`）：柱状图 y 轴从 0 起；折线图 y 轴尽量从 0 或「有意义的参考点」起，不能靠截断轴夸大差异；确需放大局部时在图上标注截断（`╱╱` 或明确写范围）。
- **fig20 教训（实测）**：v1–v5 的 `ylim` 都是 `[0 62]`，v6 起改成 `[0 65]`（`repro_fig20_matlab_v1..v10.m`）。为什么是 65——本轮对 `ref_fig20.png` 现场重测（灰度<235 的行占比>0.35，取横向网格线中心）：

| 线 | 像素 y（居中） | 反算数据值 |
| --- | --- | --- |
| 顶边框 | 69.5 | **65.01** |
| 网格 1 | 117.5 | 60.00 |
| 网格 2 | 213.0 | 50.02 |
| 网格 3 | 309.0 | 40.00 |
| 网格 4 | 405.0 | 29.98 |
| 网格 5 | 501.0 | 19.96 |
| 网格 6 | 596.0 | 10.04 |
| 底边框 | 692.5 | −0.03 |

  线性回归 `px = −9.5786·val + 692.167`；竖网格线在 x≈119.5/278/438/597/757/915.5（0/20/40/60/80/100，步长≈159.2 px）。
  结论：原图 y 轴**上界是 65 而不是 62**，最高曲线峰值 60.688 上方留了约 4.3 的余量；刻度只标到 60。**轴上限要按「实测刻度回归 + 数据最大值」算，不能凭印象**。
- 取整通则（经验）：
  1. 先由刻度线反求真实范围（有原图可测时）；
  2. 自己画新图时，上限取「数据最大值向上取到步长整数倍」并留一小段余量（如顶格到 65 同理），下限 0 或负值按物理意义；
  3. 不要为了「看起来满」把上限压到数据最大处，也不要让数据贴边框。

### 2.3 参考线与对数轴（规范/经验）

- ROC：对角线 y=x 是随机分类参照，必须画且图注写明；ROC 横轴 FPR、纵轴 TPR，两端 0–1，等比例方框避免斜率误读。PR 曲线基线是正例先验（图注注明）。校准曲线有 y=x 理想线。（这些是 ROC/PR/校准的定义性做法，属**经验/通用规范**；本语料里 ROC 仅 12 条、PR 3 条、校准 4 条，样本量不足以做统计结论，见 §4。）
- BLER vs SNR：y 轴对数，若出现「0 误码」点要在图注写「未观测到错误，记作 N/总」或移除，不能在对数轴画 ln(0)。
- 参考线在图例或图注中说明含义（`must.legend`、`typo.legend` 精神）。

### 2.4 画布与像素定位：fig20 的 `Position` 公式怎么读（实测）

`repro_fig20_matlab_v10.m` L5–6：

```matlab
W = 951; H = 817;
fig = figure('Visible','off','Color','w','Units','pixels','Position',[50 50 W H]);
ax = axes(fig, 'Units','normalized', 'Position',[119/W, (H-692)/H, (916-119)/W, (692-70)/H]);
```

- 画布 951×817 px，与参考图 `ref_fig20.png` 同尺寸；`ax` 的 `Position` 用归一化四元组 `[left bottom width height]`，由参考图像素量得：**左轴 119 px、右轴 916 px、上边 70 px、下边 692 px**。
- 换算：`left=119/951≈0.1251`，`width=(916-119)/951≈0.8381`，`bottom=(817-692)/817≈0.1530`，`height=(692-70)/817≈0.7613`。v2 的 `[0.1251 0.1530 0.8381 0.7613]` 就是同一组数的四舍五入；v3 起写回像素算式，避免手抄小数。
- 本轮对参考图的独立像素测量（灰度<235 的列占比>0.35）：**竖边框 x≈119.5 / 915.5，横边框 y≈69.5 / 692.5**——与脚本里 119/916、70/692 一致（±1 px）。
- **要点**：像素定位不是「调参玄学」，是「量出参考图外框 → 换算成归一化 Position → 导出后复测」。换一张图，先重新量它的外框，不要照搬这组数。
- 版本注释滞后：v10 文件头注释仍写「tick 20 / label 22 / title 22 bold / legend 18」，而 v10 代码实际是 **tick 22、label 22.5、title 19 粗体、legend 19**——看参数以代码为准，注释可能是上一版抄下来的。

---

## 3. 色彩怎么划

### 3.1 色盲友好与双编码

- 包内默认：**Okabe–Ito 8 色** `#0072B2 #E69F00 #009E73 #CC79A7 #56B4E9 #D55E00 #F0E442 #000000`（`specs/figure_rules.json` `typo.color_palette`，依据注为 Wong 2011, doi:10.1038/nmeth.1618）；避免红绿同用、避免 jet/rainbow、同一变量全文同色、建议 ≤6 色、灰度打印可辨。
- **颜色不只靠色相**：线型（实线/虚线/点划线）+ 标记形状（o/s/^/D/等）双编码（`typo.markers_linestyles`、`must.color_semantics`）。黑白打印时靠线型 + 标记仍可区分。
- 连续量（热图/等高线）用 sequential/diverging 色标，配 colorbar 与单位，避免 jet（`chart.matrix_heatmap`、`no.rainbow_redgreen`）。

### 3.2 fig20 的色板实测教训

- MATLAB 引擎默认模板 v1 用 R2025b 当前默认色序；v10 显式设成 `oldColors = [0 0.4470 0.7410; 0.8500 0.3250 0.0980; 0.9290 0.6940 0.1250; 0.4940 0.1840 0.5560]`（`repro_fig20_matlab_v10.m` L7–12）。
- 这四色与原图 PDF 矢量描边色一致（`curve_meta.json` `curves[].color`）。
- **事实纠正（规范/官方文档）**：v10 注释写「旧版 MATLAB 默认色板（R2014b 之前，原图同款）」——前半句不准确。这四色是 **R2014b 起至 R2024b** 的默认色序（MathWorks 官方问答「Why are plot lines colored differently in MATLAB R2014b」给出该表；R2014a 及更早是 `[0 0 1; 0 .5 0; 1 0 0; …]`）。R2025a 起默认调色板「gem」又微调为 `[0.0660 0.4430 0.7450]`、`[0.8660 0.3290 0.0000]`、…（MathWorks R2025a 发行说明 / `colororder` 文档）。
- **本机 R2025b 现场实测**（`<MATLAB_INSTALL>\bin\matlab.exe -batch` 打印 `gca.ColorOrder`）：前 4 行 `[0.0660 0.4430 0.7450] #1171BE`、`[0.8660 0.3290 0.0000] #DD5400`、`[0.9290 0.6940 0.1250] #EDB120`、`[0.5210 0.0860 0.8190] #8516D1`；共 7 行（另 3 行 `#3BAA32`、`#2FBEEF`、`#D1048B`）。
- 度量反应很诚实：`palette_cos` v1 = **0.9641**，v10 = **0.9639**（几乎没变），说明 27 维非白颜色直方图对「gem 旧新两版相邻色」不敏感；composite 从 54.78 升到 90.7 主要来自墨区 SSIM、edge F1、墨量覆盖和外接框（见 §9 表）。**结论：目标只是复刻某篇旧版 MATLAB 图时，才显式用原图色；面向新论文，配色按目标期刊/色盲友好规则重新选，不要盲目抄默认色。**

### 3.3 一致性

- 同一含义同色跨图：方法 A 在 Fig.1/2/3 都是蓝色，对照组都是橙色，改顺序就是改语义。
- 热图/色标在全文保持一致映射与量程；若子图量程不同必须各自标 colorbar。

---

## 4. 为什么选这类图（附本语料统计，启发式噪声已注明）

**选择依据：先看数据要回答的问题，而不是手头有什么图。**

| 要证明什么 | 首选图型 | 备注/禁用（包内 `chart.*`） |
| --- | --- | --- |
| 随连续自变量/时间变化（趋势） | 折线 `line`（多序列 `line_multi`）；点少加 marker | `chart.trend_line` |
| 类别间数量比较 | 柱/条形 `bar`，从 0 起；长类别名用横向 | `chart.category_bar`；不用 3D 柱 |
| 分布（中位数/离散/尾部） | 箱线 `box` / 小提琴 `violin` / 直方 `hist` / 密度 / 散点抖动 | `chart.distribution_box`；不能用只有均值的柱 |
| 构成/占比 | 堆叠柱（或点图）；饼图 ≤5 块且慎用 | `chart.composition` |
| 两变量关系 | 散点 `scatter` + 拟合线 + R² | `chart.relation_scatter`；别过度拟合 |
| 分类性能 | ROC / PR / 混淆矩阵（热图）/ 校准曲线 | 定义性做法（经验）；本语料样本极少见下表 |
| 多维矩阵/强度 | 热图 `heatmap` + colorbar；场分布 `contour`/曲面 | `chart.matrix_heatmap` |
| 流程/结构 | 矢量示意图（另属 `flow_schematic`，MATLAB/Origin 数据图引擎不负责） | `chart.flow_schematic` |
| 双 y 轴 | 默认不用；除非共享 x、量纲差极大且两轴都标清 | `chart.avoid_dual_axis` |

### 4.1 语料规模（实测，`dataset/stats.json`）

| 字段 | 值 | 字段 | 值 |
| --- | --- | --- | --- |
| `docs` | 995 | `pages` | 11184 |
| `drawings`（矢量绘图对象） | 2,100,568 | `images`（≥12pt 图像摆放） | 21,278 |
| `figures`（图题记录） | 7058 | `tables`（表题记录） | 2583 |
| `docs_with_figs` / `docs_zero_figs` | 737 / 258 | `two_col_docs` / `single_col_docs` | 413 / 582 |
| `tier_counts` A/B/C/D | 1967 / 950 / 2270 / 1871 | `data_chart_total`（A+B） | 2917 |

- 分档口径（`stats.json` `note`）：A=data_chart+强几何信号（`n_curves>=2` 或 `n_bars>=5`）；B=data_chart+弱几何；C=无 caption 信号；D=示意图/图像/热图/等高线等。注意：这是**启发式判型**，`note` 明写「所有判型为启发式，需人工抽检」；D 档不等于「非数据图」（热图/等高线被归到 D 档的 caption 类型中：本轮从 `figures_dataset.jsonl` 重算，`type=heatmap` 48 条中 A 14 / B 34，`contour_surface` 63 条中 A 16 / B 47——与 `stats.json` `tier_counts` 并不矛盾，但读表时要知道 D 的表述是概称）。

### 4.2 本轮从 `figures_dataset.jsonl` 重算的类型计数（含口径与噪声）

| 判型 `type`（caption 关键词优先） | 条数 | 说明/噪声 |
| --- | --- | --- |
| `data_chart_geom` | 1593 | caption 无信号 + 几何信号；几何子类：line_multi 885 / bar 614 / line 94 |
| `curve_metric` | 597 | 曲线类；geom_type：line 428 / line_multi 169 |
| `data_other` | 493 | 泛化数据词（含 "distribution/comparison/performance" 等）；全部落在 B 档 geom `data_other` |
| `diagram` | 1604 | 示意图类（A/B 档之外） |
| `image_visual` | 267 | 照片/视觉结果 |
| `unknown` | 2270 | = C 档 |
| `contour_surface` | 63 | caption 命中；须人工确认是曲面/等高线而非示意图 |
| `heatmap` | 48 | 其中仅 **17/48** 条 caption 含「混淆矩阵/confusion」（本轮实测），其余含 Grad-CAM、相关矩阵等 |
| `polar_spider` | 27 | 雷达/极坐标 |
| `hist_density` | 25 | 直方/密度 |
| `scatter_fit` | 18 | 散点/拟合 |
| `box_violin` | 13 | 箱线/小提琴 |
| `roc_curve` | 12 | caption 含 ROC |
| `bar` | 10 | caption 明说柱/条（其余柱子是几何判出的 bar 624 条） |
| `roc_pr` | 8 | 含 AUC/DET/EER 等一同并入此粗类 |
| `calibration_curve` | 4 | 校准曲线 |
| `pr_curve` / `pie` | 3 / 3 | PR 曲线 / 饼图 |

- **关键读法**：`bar` 的 caption 判型只有 10 条，但 `geom_type` 的 `bar` 有 624 条（A/B 档），其中 614 条来自几何信号 `geom_reason` 前缀 "geom"、10 条来自 caption。所以「柱状图常见」的证据来自几何，不来自 caption 关键词。
- A/B 档 `geom_type` 合计 2917：line_multi 1063 / bar 624 / line 540 / data_other 493 / contour_surface 63 / heatmap 48 / polar_spider 27 / hist_density 25 / scatter_fit 18 / box_violin 13 / pie 3。
- **二次验证的可用样本（实测）**：`verified_candidates.jsonl` 1967 行（全为 A 档），`verified_data_possible=true` **218 行（209 个唯一「文档+页+图号」键，9 个键重复各 2 行）**；其中 `n_data_paths>=1` 的 **168 行（162 个唯一键）** 与 `ref_clean_index.json` 的 168 行一一对应，磁盘 `dataset/ref_clean/` 有 168 个 png、无缺失。218 行几何分布：line_multi 187 / line 11 / contour 7 / scatter 3 / heatmap 3 / polar 3 / hist 3 / box 1。168 张干净参考图类型：data_chart_geom 115 / curve_metric 38 / contour 5 / heatmap 3 / roc_pr 2 / polar 2 / roc_curve 1 / pr_curve 1 / hist 1。
  ⚠ 口径提醒：**「218 条」与「168 张」不是同一集合**——168 是 218 里带彩色数据路径的子集；二者计「行」还是「唯一键」要写清，否则数字对不上。
- 结论只作量级参考：本语料是**工程/计算机/医学等混杂的 995 篇 PDF 截图级抽样**，启发式判型有噪声，不能当「学界普遍比例」引用。

---

## 5. 排版

### 5.1 三种编排结构（经验 + 本机 spec 能力）

| 排版目的 | 结构 | 怎么落 |
| --- | --- | --- |
| **对照**（同量纲多组/多方法对比） | 同轴多曲线（颜色+线型+标记）或并排子图 `(a)(b)` | 共享 y 轴时并排更易比；同轴时图例要清楚；面板标 `(a)(b)` 并在图注逐项说明（`must.panel_labels`、`num.panel_refs`） |
| **枚举**（多方法 × 多数据集矩阵） | 行=方法、列=数据集 的矩阵式面板；每格同图型同刻度 | MATLAB 引擎 `--spec` 的 `panels` 按归一化 `position` 摆；MATLAB README §4 已实测多面板 spec（spec_demo）；Origin 引擎无多面板接口 |
| **递进**（阶段/阈值递增） | 沿一方向（左→右、上→下）参数单调；共用图例与刻度；可在每面板角标参数值 | 同上；参数值写进面板标题或图内注释（`annots`） |

- 本机实测边界：MATLAB `--spec` 支持每 panel 的 `xlim/ylim/xscale/yscale/box/grid/legend/legend_loc/annots` 与 series 的 `type/ls/marker/color/lw/ms/err`（README §4）；Origin 引擎仅 `--type` 六种基础图、对数轴、轴范围、线宽、网格、图例，**多面板/参考线/自定义符号未验证**（`origin使用/README.md` §6 第 5 条）。

### 5.2 单栏 / 双栏 / 跨栏（规范）

- `specs/figure_rules.json` `layout.cross_column_rule`（CY/T 171）：双栏论文图宽 ≤ 版心 1/2 宜串文（单栏），> 1/2 宜通栏（跨栏）。`layout.width_venues`：Nature 单栏 89mm / 双栏 183mm；IEEEtran 单栏 21pc≈88.9mm；IEEE Access 实测（37 篇）单栏 8.51cm / 版心 17.71cm。
- 脚本本机预设：`paper_figure.py` `script_contract.venue_presets`：zh-journal 8.0/16.0 cm、ieee-tran 8.89/18.2 cm、ieee-access 8.51/17.71 cm，字号默认 8pt（本地默认，非国标原文）；MATLAB 引擎 `VENUE`：zh-journal 宽 8.0cm 字号 8.5 线 0.9、ieee-tran 8.89/8.0/0.75、ieee-access 8.51/8.0/0.75、none 12.0/10.0/1.0，`--layout double` 时宽=宽×2+0.4cm。
- **口径提醒（实测）**：`figures_dataset.jsonl` 的 `two_col` 字段与 `doc_layout_twocol_doc` 完全一致（Cross-tab：True/True 4493、False/False 2565），它记录的是**该论文是不是双栏排版**，不是这张图是否跨栏。所以「413 双栏 / 582 单栏」是**文档数**（`stats.json`），不能读成图数。

### 5.3 字号层级、图注、留白

- 字号层级（经验 + `figure_rules.json` `typo.*`）：轴标题 ≥ 刻度字号；面板标与轴标题同级；图例略小；**正文图内文字常见 8pt（期刊最终尺寸）**；图内不放图号/图题（`typo.no_title_inside`、`caption.figure_title_not_inside`）。fig20 是仿原图，参数远大于新论文默认（轴标签 22.5、刻度 22、标题 19 粗体、图例 19，均为 951×817 px 画布上的设定），**只用于仿制，不要当新论文字号推荐**。
- 图注在**图下方**、表题在**表上方**（`must.caption_below`、`caption.position_standard`）；本语料 `figures_dataset.jsonl` 的 `side` 字段启发式判定 A/B 档图题在图上 2904、图下 13，全量 7039 vs 19——**该字段是「图题上方/下方哪边有图表绘制块」的启发式探测，且图注常被编进正文段落，不能据此推翻规范**，只说明「本语料抽取到的图题多在图题上方区域」这一事实需人工抽检。
- 留白与边距：外框四周留白要够刻度/轴名；不要用 `tight` 类自动裁切破坏画布比例（见 §7.1）；多面板间留白统一（`position` 的 x/y/w/h 用同一套网格算）。

---

## 6. 去噪与美观（学术图的「噪」是什么）

### 6.1 噪的来源

| 噪声 | 来源 | 处理 |
| --- | --- | --- |
| 栅格截图模糊 | 把 PDF 页面按屏幕分辨率截图再放大 | 从源软件原生导出矢量 PDF/EPS + 高 dpi PNG |
| 抗锯齿/重采样糊 | 低分辨率 PNG 放大、二次 resize | 按最终物理尺寸 × dpi 导出；比较时才 resize，不把 resize 件当交付件 |
| 压缩伪影 | 有损 JPEG 存线图 | 线图/文字用 PNG（无损）或矢量；照片才用 JPEG |
| 背景噪点 | 扫描件/网格线过重/阴影 | 浅网格（`GridAlpha`）、去装饰、白底（`typo.white_bg_rgb`） |
| 拼贴压缩 | 面板拼版后再整体存一次 JPEG | 各面板矢量导出 → 矢量拼版；或各面板高 dpi PNG 无损合并 |
| 线宽/字体不一 | 多软件混拼 | 线宽一致（数据线 1 左右、轴 0.6–0.8，`typo.line_width`）、字体统一 Times/Arial/宋体/黑体（`typo.font_family`） |

### 6.2 本机实测的导出坑（图20 迭代里真正改过的）

- **`exportgraphics` 会 tight 裁白边**：v1 用 `exportgraphics(fig, ..., 'Resolution',300)` 导出 PNG 只有 **891×803**，而画布设定 951×817；v2 同样 2648×2113；v3 加 `'Padding',0` 仍 2644×2109（`gen_fig20_v1..v3.png` 尺寸实测）。v4 改成 `print(fig, '...png', '-dpng', '-r300')` 后固定 **2972×2554**（v4–v10 全部同尺寸），PDF 用 `print('-dpdf','-painters')`。
- **比较口径**：v10 的原生 PNG 2972×2554 被 LANCZOS 缩到参考图 951×817 得到 `gen_fig20_v10_951.png`（与 ref 同尺寸）；QA 独立复核：951 文件与「原图 LANCZOS 缩小」逐像素 max abs diff = 0（`qa/QA_reports` §1.2，本轮阅读 `qa/QA_REPORT.md`）。**交付交付件用原图，缩图只用于度量。**
- 矢量 PDF 生成成功：`gen_fig20_v10.pdf` 25419 B（实测存在）。`paper_figure_matlab.py` 引擎默认 `exportgraphics` 导出，有 `--spec` 时同样走该路线——**若要复刻「保住画布留白」，需在生成的 `.m` 里改用 `print`，引擎默认不替你改**（README §5 说明默认导出 exportgraphics）。
- **grid 透明度**：v10 `GridLineStyle '-'`、`GridAlpha 0.15`；网格线要淡到不抢数据但又可见。MATLAB 引擎默认无网格（`--grid` 才开），acad 样式浅点线。
- **字体统一**：v10 全图 Helvetica（MATLAB 引擎 acad=TImes、default=Helvetica 类默认）；中文图选宋体/黑体/微软雅黑并保持轴名与图例同族。

---

## 7. 图内严谨度

- **数值一致**：图中数字与正文/表格/摘要一致；最终图的 y 值不能超出轴上限导致被裁，峰值 60.688 与上限 65 的匹配就是实测过的（§2.2）。
- **单位**：每条轴有量与单位；图注/表注单位与轴一致；颜色条有色标单位。
- **误差棒定义与 n**：见 §1.3。
- **参考线含义**：对角参考线、阈值线、均值线写进图例/图注。
- **图例不遮挡数据**：fig20 的图例框位置按像素修正到归一化 `[0.7108 0.7160 0.2524 0.1750]`（v7→v8→v9 三次改位置，见 §9 表与 `repro_fig20_matlab_v7/v8/v9/v10.m`）。自动 `'northeast'` 在数据贴右上时会压线，要手调 `Position` 或换角落，最终人工看一眼。
- **颜色不只靠色相**：见 §3.1。
- **坐标起点与截断轴**：柱状图从 0；截断轴必须显式标注；不能悄悄 `ylim` 截掉负值。
- **可复现**：每张图保留 **数据 + 出图脚本 + meta**。MATLAB 引擎输出 `<stem>_paper_figure_matlab.m`（可独立 `run()` 复跑）和 `<stem>.matlab.meta.json`（引擎/版本/m 文件/输入数据 sha256/图型/尺寸/耗时/returncode/输出存在性）；Origin 输出 `<stem>.origin.meta.json`（引擎/版本/plot_code/命令样本/export_ok/failed_cmds）。fig20 实验留了 `data_fig20.csv`、`curve_meta.json`、`repro_fig20_matlab*.m`、`sim_v*.json`、`curve_fidelity_v10.json`、`extract_fig20.py`。

---

## 8. 去 AI 味自检清单（科研人员版）

> 目的：让图像是「研究者为了讲清一个发现而做」，不是「模板工人填参数」。

- [ ] 画之前能一句话说出：**这张图要证明什么？读者看完应该下什么结论？** 说不清就先不画。
- [ ] 图型是由「数据要回答的问题」推出来的（§4 表），不是「手头有折线函数」。
- [ ] 数据是真的：没有实验/仿真是多少就画多少，**不编造数据、不编造误差棒、不编造 n**。
- [ ] 数据不足就写不足：点数少、缺重复、只有单次仿真，都要在图注/正文说明，不用装饰掩盖。
- [ ] 轴范围/单位/刻度是自己量过、算过的（例：ylim 65 由刻度回归得到），不是默认值抄来。
- [ ] 配色/线型/标记是**先定语义**再定的：同一方法全文一致，灰度能分，色盲能分。
- [ ] 图例、面板标、注释不压数据；缩到最终印刷尺寸尚可读。
- [ ] 精度校准是**像素测量迭代**（量原图 → 改一个参数 → 重导出 → 再量 → 对比度量），不是一次生成就交。
- [ ] 不套模板：模板给底线（字号量纲、单栏双栏、误差棒语义），「这张图特别在哪里」由论文主张决定。
- [ ] 交付前问：换个人拿这份数据+脚本，能不能复现同一张图？（能 → 合格）

---

## 9. 少提示词速用（8 条可复制模板）

**输入最小集**（每条提示词只给这些即可，其余走默认）：`数据文件 + x 列 + y 列 + 图型 + x轴标题/单位 + y轴标题/单位 + 图例名 + 风格/目标期刊 + 导出格式`。

> 通用规则：脚本用 `python` 绝对路径；MATLAB 引擎默认调 `<MATLAB_INSTALL>\bin\matlab.exe`（`<MATLAB_INSTALL>\bin\matlab.exe` 许可报错不要用）；Origin 必须用带 pywin32 的 `python`。

1. **MATLAB 基础折线（多序列）**
   `用 MATLAB 画标题为 "<title>" 的折线图：数据 <csv>，x=<列>，y=<列1>,<列2>，图例 "<名1>,<名2>"，x 轴 "<xlabel>"、y 轴 "<ylabel>"，风格 acad，venue <zh-journal|ieee-tran|ieee-access>，single 栏，导出 pdf+png 到 <outdir>/<stem>。`
2. **MATLAB 误差棒实验图**
   `用 MATLAB 画 <图型>：数据 <csv>，x=<列>，y=<均值列>（同表带 <y>_sd 列），图例 "<名>"，轴 "<xlabel>"/"<ylabel>"，--error auto，风格 acad，single 栏，导出 pdf+png；并在图注写 "mean ± SD, n=<每组 n>"。`
3. **MATLAB 多面板 spec（对照/枚举/递进）**
   `用 MATLAB 按 spec 画 2×2 面板：数据 <csv 或矩阵 csv>，panel 位置 (a)(b)(c)(d) 分别画 <每格说清：x、y、图型、轴标题>；共享 <xlim/ylim>；面板标题写 "(a) <阶段名>"；色板 <Okabe-Ito 或指定 RGB>；同一变量同色；导出 pdf+png。spec 见 MATLAB使用/README.md §4。`
4. **MATLAB 对数轴曲线（BLER vs SNR 类）**
   `用 MATLAB 画折线：数据 <csv>，x=SNR(dB)，y=<各方案误码率列>，--logy，y 轴 "BLER"，x 轴 "SNR (dB)"，xlim <a,b>，ylim <1e-6,1>，只标 10^n 主刻度，图例 "<方案列表>"，风格 acad，导出 pdf+png。`
5. **MATLAB 箱线/直方/热图（一行命令）**
   `用 MATLAB 画 <box|hist|heatmap>：数据 <csv>（热图用矩阵 <matrix.csv>，行=<y标签> 列=<x标签>），<相应轴标题>，风格 acad，导出 pdf+png。`
6. **Origin 基础折线（COM）**
   `用 Origin 画折线图：数据 <csv>，x=<列>，y=<列1>,<列2>；轴标题 "<x>" / "<y>"；图例 "<名1>||<名2>"；--xlim "<a,b>" --ylim "<c,d>"；--logy 若需要；导出 pdf+png 到 <outdir>/<stem>。`
7. **Origin 误差棒/复杂版式（走 GUI）**
   `Origin 桥不支持的 <误差棒|参考线|多面板|自定义符号>：请用 python 的 python 启动 Origin COM 数据表，然后切换到 Origin GUI 用 <模板.otp> 设置 <误差棒/参考线/布局>，导出 pdf+png。`
8. **仿制/校准一张参考图（fig20 模式）**
   `以 <ref_png> 为参考，用 MATLAB 复刻：数据 <csv 由 <extract 脚本> 反演>，先量参考图的轴框像素、刻度线、图例框、字号、线宽与色值，写进 <repro.m>；每轮导出后用 figure_similarity.py 量 composite，逐项看 ssim_ink/edge_f1/ink_cov/palette_cos/bbox_iou，只改一个参数并记录到 sim_v*.json；最后报四曲线 L1 保真（sim_metrics_v2.py 的 compare_curves）。`

**若只要常见数据图、不要商业软件**：用 `scripts/paper_figure.py --csv <csv> --type line|bar|scatter|box --venue ieee-tran --layout single --formats pdf,png`（包内 README 三节，参数最全）。

---

## 10. 实测证据表（全部数字可点回源）

### 10.1 fig20 MATLAB 逐版迭代（源：`experiments/fig20_5gev/sim_v*.json`；v3 无 sim 文件）

| 版本 | composite% | ssim_ink | edge_f1 | ink_cov_sim | palette_cos | bbox_iou | 主要改动（源：`repro_fig20_matlab*.m` diff） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v1 (`repro_fig20_matlab.m`) | **54.78** | 0.6157 | 0.2818 | 0.4712 | 0.9641 | 0.8782 | 默认模板：字号 10、线宽 1.5、ylim [0 62]、exportgraphics |
| v2 | 54.71 | 0.6817 | 0.1424 | 0.816 | 0.9148 | 0.8702 | 像素画布 951×817；axes Position 归一化；线宽 1.15；字号 11/10；ylim 62 |
| v3 | —（无 sim 文件） | | | | | | 轴框像素精确 `[119/W, (H-692)/H, (916-119)/W, (692-70)/H]`；exportgraphics Padding 0；PNG 2644×2109 |
| v4 | 64.74 | 0.7608 | 0.4677 | 0.599 | 0.869 | 0.8474 | 改用 `print -dpng -r300 / -dpdf -painters` 保住画布（PNG 2972×2554）；线宽仍 1.15、字号 11 |
| v5 | 72.71 | 0.7419 | 0.5152 | 0.8265 | 0.9472 | 0.9553 | 字号放大：tick 20 / label 22 / title 22 / legend 18；线宽 1.5 |
| v6 | 88.97 | 0.8472 | 0.8116 | 0.9768 | 0.9538 | 0.9803 | 线宽 **1.9**；**ylim [0 65]**；字号 26/26/26/21 |
| v7 | 89.25 | 0.8432 | 0.8126 | **0.9915** | 0.9616 | 0.9803 | label 24、title 22、legend 20；图例框 Position `[0.705 0.615 0.26 0.25]` |
| v8 | 88.2 | 0.8435 | 0.7935 | 0.9742 | 0.9589 | 0.9803 | legend 19；Position `[0.688 0.633 0.255 0.195]` |
| v9 | 90.53 | 0.8704 | 0.8688 | 0.919 | 0.9466 | 0.9735 | label 22.5、title 19（粗体）、tick 22；legend 19；Position `[0.7108 0.7160 0.2524 0.1750]` |
| v10 | **90.7** | 0.8704 | 0.8687 | 0.919 | **0.9639** | **0.9735** | 显式 `oldColors` 四色覆盖默认色序（其余同 v9） |
| Origin v1 (`sim_origin_v1.json`) | 44.0 | 0.7232 | 0.1062 | 0.3729 | 0.9459 | 0.6927 | Origin 默认版式；PNG 3216×2280；`gen_ink_cov` 0.0248 vs ref 0.0666 |
| Origin v2 (`sim_origin_v2.json`) | 45.37 | 0.7083 | 0.1089 | 0.514 | 0.8696 | 0.6993 | 目录里只有 `gen_fig20_origin_v2_951.png` 与度量 JSON，生成脚本/meta 未留档，改动内容不可考（不补写） |

- 读表要点：composite 不单调（v7→v8 从 89.25 掉到 88.2，因图例位置/字号调整让墨量覆盖 0.9915→0.9742、edge F1 0.8126→0.7935）；**v9 的 ink_cov（0.919）比 v7（0.9915）低，但 SSIM（0.8704）与 edge F1（0.8688）高，composite 反而高**——单看一项会误判。v10 相对 v9 只改颜色，palette_cos 0.9466→0.9639（+0.0173），composite +0.17。
- 剩余差距：MATLAB README 更新后的 §6 写明「未达 95% 的如实说明：剩余差异集中在文字字形与抗锯齿的 1px 级差别（放大对比与 diffmask 实测）；不以对指标过拟合的方式（如字形抖动）刷分」——引 README 口径，本轮未重复做该差异归因实验。
- Origin 两版是对「MATLAB 风格原图」的仿制，分数低**只说明 Origin 默认版式与该原图差异大**（墨量只有参考的 0.0248/0.0342），不等于 Origin 出图质量差；Origin 的强项是模板/GUI 精修（未在本实验逐项验证）。

### 10.2 fig20 曲线保真（源：`curve_fidelity_v10.json`，由 `sim_metrics_v2.py` 的 `compare_curves` 口径产出）

| 曲线（对应 `data_fig20.csv` 列） | 比较列数 `n_cols` | MAE (px) | 最大绝对误差 max_abs_err_px | R²（像素坐标） |
| --- | --- | --- | --- | --- |
| 1（phi_0，蓝） | 412 | 1.08 | 3.5 | 0.9994 |
| 2（phi_10，橙） | 477 | 1.09 | **11.0** | 0.9995 |
| 3（phi_20，黄） | 474 | 1.21 | 2.5 | 0.9996 |
| 4（phi_30，紫） | 549 | 1.34 | 5.0 | 0.9999 |

- 口径（读脚本得出）：`compare_curves` 在逐列上取饱和/深色像素的纵向中心（中位数）比较仿制图与原图的像素 y 轨迹；R² 是**像素坐标上的**决定系数，不是数据值回归；`n_cols` 是参与比较的像素列数，不是 158 个矢量点。最大误差 11.0 px（第 2 条）也如实列出。

### 10.3 度量脚本自验与边界

| 项 | 值 | 源 |
| --- | --- | --- |
| v2 权重 | 0.15·SSIM_ink + 0.40·edgeF1(2px容差) + 0.15·ink_cov + 0.10·palette + 0.20·bbox_iou | `figure_similarity.py` 头部与 `compare()`；`sim_*.json` 的 `note` |
| `--selftest` | self 1.0 / noisy 0.9928 / blank 0.1342 / random 0.199 / other_chart 0.2617（本轮重跑 PASS） | 现场运行输出；`figure_similarity.py --selftest` |
| 整图灰度 SSIM 骗分 | 合成自验样本 ref vs 纯白：**0.9306**（SSIM_ink 同值）；真实 fig20 ref vs 纯白：**0.8178**（本轮现场） | 现场用 `ssim(..., data_range=255)`（skimage）；自验样本在 `figure_similarity.py::selftest` |
| 空白图在 v2 下 | SSIM_ink 0.8945、edge_f1=ink_cov=palette_cos=bbox_iou=0 → composite **0.1342**（本轮现场调 `compare`）；独立 QA 用真实 ref 对纯白同尺寸图得 composite **11.94%**（ssim_ink 0.796） | 现场输出；`qa/QA_REPORT.md` §1.3 |
| 独立 QA 复核 | v10 五分量与 composite 0.9070 复算一致；结构被破坏的平移半幅图仍得 62.62%；真实 ref vs v7 得 89.25 | `qa/QA_REPORT.md` §1.2–1.3（只读，本轮未改） |
| `sim_metrics_v2.py --selftest` | shifted-3px：n_cols 241, mae 3.0, max 3.0, r2 0.988 PASS | 本轮现场重跑 |
| fig20 ref 尺寸/内容 | 951×817 RGB，墨量占比 0.0666（v10 951 版 0.0612；v1 0.1414） | `sim_v1/v10.json` `ref_ink_cov`/`gen_ink_cov`；本轮 PIL 复测一致 |

### 10.4 引擎实测清单（源：两份 README + QA_REPORT，都是包内已有实测记录）

| 引擎 | 实测可用的能力 | 已知坑/边界 |
| --- | --- | --- |
| MATLAB R2025b（`<MATLAB_INSTALL>\bin\matlab.exe`，25.2.0.2998904） | 9 种基础图型 line/line_symbol/scatter/bar/area/stem/box/hist/heatmap 全部 `returncode 0`、PDF+PNG 落盘；`--spec` 多面板；`--style acad|default|origin`；`--venue`×`--layout`；误差列自动；输出 `.m`+meta | acad 需显式 axes Position 防 300dpi 裁切；bar 需列向量 `y0(:)`（已修）；heatmap 表头需跳过非数值行；`E:\MATLAB\` 许可报错不要用；冷启动约 38.7s（README 记录） |
| Origin 2026（`<ORIGIN_INSTALL>\Origin64.exe`，COM `Origin.ApplicationSI`，@V 10.30018） | `newbook`→填列→`plotxy`（200/201/202/203/204/206 六种 plot code）→轴范围/对数轴/line-width/`--grid`→`expGraph` 导出 pdf/png；图例 `\l(i)` 多行；中文标签；`||` 换 CRLF | 图例换行不能用字面 `\n`；`--width-cm/--height-cm` 未验证成功（`page.width=12` 导出 PNG 仅 6×5 px，脚本已不发送、只记 warning）；误差棒/多轴/多面板/参考线未验证；`col(1)={...}` 只接受数值；只有带 pywin32 的 `python` 能跑；首次 Dispatch 约 11s；脚本不主动关闭实例；安装根目录顶层 518 个模板（.otp 144/.otpu 345/.opju 29） |

- 测试环境现场复核：`--help` 的 `--type` 选项我本轮亲测为 MATLAB `{line,bar,scatter,line_symbol,area,stem,box,hist,heatmap,subplots}`、Origin `{line,scatter,line_symbol,bar,area,box}`；MATLAB docstring 提到的 `errorbar` 不在 choices 里（误差棒走误差列/spec），Origin docstring 提到的 `--error-col/--error` 不在 `--help` 里。
- `manifest.json` 与 D 盘镜像存在不同步（QA_REPORT §5.2–5.3 记录：E 盘 2 个 origin 文件 manifest 过期、D 盘镜像落后）。**不属于本稿修改范围**，本稿只在 `knowledge_draft/` 新建文件；并入包时请 lead 先收口。

---

## 11. 常见反模式（踩过的坑速查）

| 反模式 | 为什么会错 | 正确做法 | 依据 |
| --- | --- | --- | --- |
| 用整图 SSIM 当「像不像」的唯一指标 | 稀疏线图白底占 90%+，空白图对自验样本得 0.9306、对 fig20 ref 得 0.8178 | 用 v2 五项 composite + 分层看分量 | §10.3 实测 |
| 单看 composite 不看分量 | composite 不单调：v7→v8 从 89.25 掉到 88.2（图例位置/字号调整后 ink_cov 0.9915→0.9742、edge F1 0.8126→0.7935）；v9 的 ink_cov 更低（0.919）却靠 SSIM/edge F1 拉回 90.53 | 每次改动同时看 5 分量与差异图，回退坏改动 | §10.1 |
| 用 `exportgraphics` 后不加检查就交 | 会 tight 裁掉画布留白（951×817 → 891×803） | 需保留画布留白时用 `print -dpng -r300` / `-dpdf -painters`，并核对输出像素尺寸 | §6.2 实测 |
| 把 resize 后的 951 图当交付件 | 是度量用中间件（LANCZOS 缩小，max diff 0 只说明它忠实缩小） | 交付用原图 `gen_fig20_v10.png/pdf`；缩图只进相似度脚本 | §6.2、QA §1.2 |
| 把「默认色」当「色盲安全」 | MATLAB gem / 旧默认色序不是按色盲友好设计；v1 palette_cos 已 0.9641 | 新论文用 Okabe-Ito + 线型/标记双编码；只有复刻旧图才照抄原色 | §3.1–3.2 |
| 凭印象设 `ylim` | 原图实际 65，拍脑袋写 62 会让顶边框位置/空心留白全错（v1–v5 都是 62） | 用刻度线像素回归求范围（px=−9.5786·val+692.167） | §2.2 实测 |
| 相信文件头注释 | v10 注释写 title 22 bold，实际代码 title 19 | 以代码/实测参数为准，注释当线索 | §2.4 |
| 让 Origin 桥发 `page.width/height` | 实测导出 6×5 px 废图 | 不传宽高；需要物理尺寸用 GUI/模板或 MATLAB/matplotlib | Origin README §3/§6 |
| 图例用 `\n` 换行 | LabTalk 把字面 `\n` 当字符，图例竖排/截断 | 用真实 CRLF（脚本 `||` 分隔已转） | Origin README §6.1 |
| 把 Origin 默认版式的低分当「Origin 差」 | 44.0/45.37 是「Origin 默认 vs MATLAB 风格原图」的差异 | 对比要同条件；Origin 走模板/GUI | §10.1 |
| 编造误差棒/n/样本量 | 违反 `no.fabricated_data` 与学术底线 | 没有统计就不画误差棒，图注写明单次仿真 | `figure_rules.json` `err.*` |
| 用饼图比较数量 / 3D 柱 | 视觉编码错误 | 柱/条形或点图 | `chart.category_bar`、`chart.avoid_3d_chartjunk` |
| 图注写在图上方 | 与规范相反 | 图题图下、表题表上 | `must.caption_below` |

---

## 12. 复现与交付口径（每张图留什么）

| 产物 | 例（fig20 实验） | 说明 |
| --- | --- | --- |
| 数据文件 | `data_fig20.csv`（158 行×5 列） | 原始/反演数据分开标；`curve_meta.json` 记标定与曲线点数 |
| 反演/提取脚本 | `extract_fig20.py` | 记录数据从哪来、如何换算 |
| 出图脚本 | `repro_fig20_matlab_v10.m` / 引擎生成的 `<stem>_paper_figure_matlab.m` | 可独立 `run` 复跑 |
| 元数据 | `<stem>.matlab.meta.json` / `<stem>.origin.meta.json` | 引擎/版本/数据 sha256/returncode/输出存在性/告警（`failed_cmds`、`warnings`） |
| 原图 | `gen_fig20_v10.png`（2972×2554 @300dpi）+ `.pdf`（vector） | 交付件 |
| 度量 | `sim_v10.json`、`curve_fidelity_v10.json`、`figure_similarity.py`、`sim_metrics_v2.py` | 证明「像」的量化证据与口径 |
| 版本轨迹 | `sim_v1..v10.json` + `repro_fig20_matlab*.m` | 每版只改一处，能回看是哪一步贡献了多少 |

- 复现命令（绝对路径解释器）：
  - `"python" "D:\dsh-local\skills\通用学术插件包\MATLAB使用\paper_figure_matlab.py" --data <csv> --type line --x <x> --y <y1,y2> --outdir <out> --stem <stem> --formats pdf,png --venue ieee-tran --style acad`
  - `"python" "D:\dsh-local\skills\通用学术插件包\origin使用\paper_figure_origin.py" --csv <csv> --type line --x <x> --y <y1,y2> --outdir <out> --stem <stem> --formats pdf,png`
  - `"python" "D:\dsh-local\skills\通用学术插件包\MATLAB使用\figure_similarity.py" --ref <ref.png> --gen <gen.png> --out <metrics.json>`
  - `"python" "D:\dsh-local\data\academic\proficiency\sim_metrics_v2.py" --selftest`

---

## 13. 诚实边界（必读）

1. **composite 是工程代理指标**：五项加权只是「像不像同一张图」的粗略量化，不是人眼等价，也不是「和原图像素级一致」的证明；只用于同一张图仿制迭代的前后对比，**跨图比较无意义**（脚本注释与 QA 结论一致；QA 的平移半幅样本仍得 62.62%）。
2. **fig20 的 90.7 只说明「在 951×817、这套 CSS/字体/色板下与该参考图接近」**，不说明这套参数能推广到其他图；25.2.0 的 Windows 渲染也有平台字体差异。
3. **本语料的统计全是启发式**：`stats.json` 自己写了「所有判型为启发式，需人工抽检」；type 由 caption 关键词优先、无关键词再看几何；`side` 字段是启发式探测（A/B 档 only above 2904/below 13 不应当作「规范说图题在上」）；`two_col` 是文档级属性。仅可作量级参考。
4. **218 与 168 口径不同**：218 是 `verified_data_possible=true` 的行数（209 唯一键），168 是其中带彩色数据路径的行数/参考图文件数（162 唯一键）。
5. **反演数据不是实验数据**：fig20 的 `data_fig20.csv` 来自 PDF 矢量路径+像素标定，只用于仿制与教学；`curve_fidelity_v10.json` 的 R² 是像素列中心线对比的 R²，不是数据拟合优度。
6. **引擎能力以 README 与 `--help` 实测为准**，docstring 有滞后文案（见 §10.4）；Origin 的误差棒/多面板/参考线未在桥接层验证，需要时用 GUI 或 MATLAB/matplotlib。
7. **本稿是草稿**：所有路径指向 `_work/proficiency/knowledge_draft/`；未修改 `通用学术插件包/` 任何文件，未写 C 盘（本轮仅读了 MATLAB prefdir 缓存确认存在，未改）。

## 附：自动矢量重绘工具（2026-12-24，`MATLAB使用/auto_redraw.py`）

熟练度实验 168 张自动重绘的「少提示词 → 矢量图元反演 → MATLAB 重绘 → 度量 → 参数扫描选优」已固化为包内工具（`D:\dsh-local\skills\通用学术插件包\MATLAB使用\auto_redraw.py`，配套 `figure_similarity.py` 与 `examples/auto168_best_params.json`）。用法见 `MATLAB使用/README.md` §8。

**关键经验（来自 168 张实测）**：
- 矢量图元抽取顺序：曲线（`type='s'` items≥4）→ 短描边 → 长直线/轴框 → 小填充（`f`/`fs`，含彩色标记）→ 其余填充（字形/块）→ `extended` group clip 的细矩形（平铺网格）；缺一类就少一类线，先看 `stats` 再看图。
- 参数扫描 8 个单因素即可覆盖主要收益（v12 在 geom3 上对 85–95 段 107 张重扫：856 个变体、41 张提升、≥95 31→35）：`ts090`（字号×0.9，文本多的图最优）、`cw115`（线太细的图）、`cw085`（粗线图）、`sw120`、`ms085`、`gw075`（密网格图）、`ms115`、`cw130`（低分图加粗）。逐图取最优，**不要一刀切**。
- 中位从 85.48（v2 初版）→ 87.69（v10）→ 91.67（v11，零面积线段修复）→ 91.91（v12/v13 参数扫描）→ 92.32（v14，子路径拆分修复）→ 92.33（v15）→ 92.59（v16，dashes 修复）→ 92.72（v17）→ 92.72（v18，≥95 43）→ 92.72（v19）→ 92.84（v22 细线宽扫描）→ 92.84（v23）→ 92.91（v24 小描边标记）→ 93.45（v25，嵌入位图贴回）→ 93.45（v26 位图图参数扫描）→ 93.45（v28 微点线淡化）→ 93.45（v29 极平坦曲线）→ 94.25（v30 fill 路径多字形子路径拆分）→ 94.40（v31）→ 94.46（v32）→ 94.51（v33 dash_light curves）→ 94.51（v34）→ 94.51（v35 旋转文字+合并 span 修复）→ 94.51（v39 贝塞尔等值线）→ 94.77（v40 clip scissor 裁剪）→ 94.77（v41）→ 94.785（v42）→ 94.785（v43）→ 94.80（v44）→ 94.80（v45）→ 94.95（v46）→ 95.155（v47）→ 95.235（v48）→ 95.235（v49）→ 95.28（v50）→ 95.28（v51）→ 95.28（v52）→ 95.28（v53）→ 95.325（v57）→ **95.345（v58，geom26 全量重渲；均值 94.71、≥95 105、≥90 157、≥85 166、最高 98.50、最低 81.47）**；≥90 从 1 → 157 张，≥95 105 张，≥85 166 张，最大 98.50，最低 81.47。**根因 3（v16）**：PyMuPDF `get_drawings()` 的 `dashes` 字段（74/168 张有）被抽取器丢弃 → 新增 `parse_dashes`、`make_m` 的 `_dash_style`（`--`/`:`/`-.`）。**根因 2（v14）**：`path_points` 把一条 drawing 内多条互不相连的线段首尾相接 → 斜线伪影（99 的竖网格线，修复后 99 73.58→85.26）；新增 `path_points_split` 按不连续点切子路径。**关键根因（v11）**：PyMuPDF 的 `Rect.intersects()` 对零面积矩形（height=0 或 width=0 的纯水平/垂直线段，如 151 的灰框 `.14902` 色 `.105pt`）恒返回 False，抽取器第一行 `if not r.intersects(rect): continue` 把整条线段跳过 → 改为 is_line 分支后 140/168 张提升（151 70.40→83.34）。剩余 <80 的 14 张（98/99/127/50/152…）是字形/点阵/位图等结构性缺失。
- 度量诚实边界：`composite` 是工程代理指标（墨区SSIM 0.15 + edgeF1 0.40 + 墨量 0.15 + 配色 0.10 + 外接框 0.20），不是人眼等价；`figure_similarity.py --selftest` 先 PASS 再用。

---

## 附二：权威规范与「去 AI 味」（2026-12-24 第 95 轮广查，详版 `knowledge/11-MATLAB与Origin学术制图权威规范学习.md`）

- **默认参数坑**：MATLAB `LineWidth` 0.5 pt / `MarkerSize` 6 / `FontSize` 10（缩到 3.3 in 栏宽 ≈4.7 pt）；Origin 2025b 起默认宽页/小边距/图层框/粗轴/刻度自动 45°（Reset → Reset All to Classic 恢复）。
- **期刊数字**：Elsevier 7 pt（上下标 6）、30/90/140/190 mm、300/500/1000 dpi；Nature 89/183 mm、Arial/Helvetica、分图 8 pt 粗体、矢量优先；Springer 线宽 ≥0.3 pt、线图位图 ≥1200 dpi。
- **GB/CY**：GB/T 7713.2—2022（图号连续、图题下方、「量/单位」、单位正体）、CY/T 171—2019（图例系统完备、指引线不相交、有标值时原点用 0 不宜画箭头）、GB/T 4457.4—2002（粗:细=2:1）、GB/T 4728（电气符号）；**无专用科研绘图 GB**；参考文献已换 GB/T 7714-2025（2026-07-01）。
- **推荐参数**：定最终尺寸→定字号；全图同一无衬线（英文 Arial）；数据线 1.2–1.5 pt、轴 0.75–1 pt、网格 0.25–0.5 pt 浅灰；刻度朝内；≤6 色、Okabe–Ito、灰度可辨；`tiledlayout` + (a)(b)(c)；矢量 PDF 或 1000–1200 dpi；`exportgraphics(...,'Width',w,'Height',h,'Units','inches')`（R2025a+）。
