---
name: origin-matlab-figure-craft
description: >-
  用「少量提示词」调度 MATLAB R2025b 与 Origin 2026 两个本地引擎画精确、复杂、严谨的学术数据图，
  并知道什么时候该改用 matplotlib 引擎 paper_figure.py。覆盖：选引擎的路由规则、从数据到图到度量
  到交付的工作流、像素校准迭代法（以 5G Evolution Figure 20 的 10 轮仿制实测为例）、度量脚本的
  骗分陷阱与自验、两引擎实测能力与坑、必守规则与常见反模式。当用户说「用 MATLAB 画…」「用 Origin
  画…」「复刻/仿制这张论文图」「多面板 spec」「误差棒」「导出矢量 PDF」「图没画对/图例遮挡/轴上限
  不对」「图看起来像 AI 模板」时加载。
---

# Origin / MATLAB 学术绘图工艺（少提示词 · 精确 · 严谨）

> 草稿 · 2026-12-23 · 熟练度实验知识产物。
> 本 skill 与包内 `knowledge/08-Origin-MATLAB-学术绘图通法与原理.md` 配套：08 讲「为什么这样画」，
> 本 skill 讲「怎么用少量提示词把两个引擎开起来、画对、量准、交付」。
> 证据标签沿用 `specs/figure_rules.json`：**实测** / **规范** / **经验**。数字出处见 08 与 `SUMMARY.md`。

## 0. 先判该不该用这个 skill

- 用户要的是**数据图**（折线/柱/散点/面积/箱线/直方/热图/多面板）且手头有 CSV/数值表 → 本 skill。
- 用户要的是**示意图/架构图/流程图/照片/显微图** → 不用本 skill（数据图引擎不渲染这些，见 §4 边界；
  流程图走 mermaid/archify 或包内 `skills/standard-flowchart`、`skills/whale-girl-block-diagram`）。
- 用户要的是**仿制/复刻某张已发表论文图** → 本 skill 的「像素校准迭代法」（§3）是核心，别直接套默认模板。
- 用户只是要「随便画一张」、无目标期刊/版式要求 → 仍默认用 MATLAB 引擎（`MATLAB使用/paper_figure_matlab.py --style acad`，几行就出图）；只有用户明确点名 matplotlib/Python 才回落 `scripts/paper_figure.py`。

## 1. 路由：MATLAB vs Origin vs paper_figure.py

| 需求 | 首选 | 理由（实测依据） |
| --- | --- | --- |
| 精确仿制参考图、逐像素调字号/线宽/图例框/轴范围 | **MATLAB 引擎** | v1→v10 从 54.78 校准到 90.7（`sim_v*.json`）；可直接改生成的 `.m` |
| 多面板 `(a)(b)`、每面板独立 xlim/ylim/对数/注释 | **MATLAB `--spec`** | spec 支持 `panels[].position/xlim/ylim/xscale/yscale/box/grid/legend/annots` 与 `series[].type/ls/marker/color/lw/ms/err`（README §4 实测，spec_demo 1959×738） |
| 误差棒（`<y>_sd/_sem/_ci95` 自动识别） | **MATLAB 引擎** | `--error auto`；Origin `--help` 无误差棒选项（docstring 里的 `--error-col` 是旧文案） |
| 热图 / 箱线 / 直方 / 面积 / 针图 / 带符号折线 | **MATLAB 引擎** | 9 种基础图型实测 `returncode 0`（README §6） |
| 交付 Origin 工程文件、要 Origin 默认/模板版式、GUI 精修 | **Origin 引擎 + GUI** | 2026 年式的 COM+LabTalk 可建数据表、画图、导出；复杂模板/GUI 在软件里做 |
| 用户明确点名 matplotlib/Python；或两引擎都不可用/未接入（交付里写明原因） | 回落 `scripts/paper_figure.py`（matplotlib） | 包内参数最全；**不是默认路线**（环境已提供 MATLAB/Origin 时默认优先它们） |
| 只是仿 Origin 版式 | `paper_figure_matlab.py --style origin` | MATLAB 仿 Origin 版式，不是 Origin 导出，meta 必须记 MATLAB；“不想起 COM”不是改走 matplotlib 的回落理由 |

**环境要求（作者环境实测于 2026-12-23，供参考；具体以你的机器为准）**
- MATLAB：需 R2025b 级安装；用环境变量 `MATLAB_EXE` 或 `--matlab` 指向你的 `matlab` 可执行文件（默认取 PATH 里的 matlab）；Windows 上 `-batch` 无界面可用（作者环境冷启动约 38.7 s）。多个 MATLAB 安装共存时，选许可可用的那个。
- Origin：需 Origin 2026（或兼容版本），COM ProgID `Origin.ApplicationSI`；首次 Dispatch 可能较慢（作者环境约 11 s）；脚本只设 `Visible=0`、**不主动关闭实例**；Origin 自己会往系统用户目录写配置缓存（软件行为）。
- 解释器：MATLAB 引擎只用标准库，任意 Python 3 可跑；Origin 引擎必须带 `win32com` 的 Python（当前解释器有，或用 `WIN32_PY` 指定一个已安装 pywin32 的解释器）。

## 2. 工作流：数据 → 图 → 度量 → 交付

```
① 明确主张：这张图要让读者得出什么结论？（说不出就不画）
② 数据就位：CSV（x + 若干 y 列；误差列命名 <y>_sd/_sem/_ci95/_err/_errlo/_errhi）；
   保留数据来源/反演脚本/口径；缺失值显式处理，不静默补 0
③ 选引擎（§1）与图型（08 §4：趋势→折线 / 比较→柱 / 分布→箱线直方 / 构成→堆叠 /
   关系→散点 / 分类性能→ROC·PR·混淆矩阵·校准 / 矩阵→热图）
④ 起最小提示词（§5 模板）：数据 + x/y + 图型 + 两轴标题含单位 + 图例 + 风格/venue + 导出格式
⑤ 检查产物：PDF+PNG 落盘、PNG 尺寸、meta（returncode、outputs、failed_cmds、warnings）
⑥ 读图自检：轴名单位、图例不压数据、刻度可读、线型+标记可辨、误差棒定义与 n 在图注
⑦ 有参考图时做校准迭代（§3）并记录每版度量 JSON
⑧ 交付：原生矢量 PDF（+高 dpi PNG）+ 数据 + 脚本/meta + 度量文件；图注给定义
```

- 引擎输出（实测）：MATLAB → `<stem>.pdf`、`<stem>.png`、`<stem>_paper_figure_matlab.m`（可独立 `run` 复跑）、`<stem>.matlab.meta.json`；Origin → `<stem>.pdf`、`<stem>.png`、`<stem>.origin.meta.json`。
- 批量画多张图：把多张图写进一个 `.m` 或一个 Python 循环，减少 `-batch` 冷启动次数（README 建议，经验）。

## 3. 像素校准迭代法（有参考图时必用）

> 源于 5G Evolution Figure 20 仿制：MATLAB 10 个版本的每一版只改 1~3 个参数，重导出、重量、记 `sim_v*.json`。
> 完整证据表见 08 文档 §10。

1. **反演数据**：若有 PDF 矢量路径，用 PyMuPDF `page.get_drawings()` 取彩色描边路径 + 轴网格像素标定换算数据坐标（`extract_fig20.py`、`curve_meta.json`：x 0..100 ↔ 68.55..259.77 px，y 0..60 ↔ 226.4..88.33 px；4 条曲线各 158 点）。**标注「反演数据，仅供仿制校验」**。
2. **量参考图**（像素）：画布尺寸（951×817）、轴框（左 119 / 右 916 / 上 70 / 下 692 px → `Position=[119/W,(H-692)/H,(916-119)/W,(692-70)/H]`）、刻度线与步长、网格线、线宽、字号、图例框、色值。
3. **单参数迭代**，每版记一行（`sim_v*.json` 的五个分量 + composite）。示例轨迹：默认模板 54.78 → `print` 保住画布 64.74 → 放大字号 72.71 → 线宽 1.9 + ylim 65 → 88.97 → 调图例/字号 → 89.25 → 90.7。
4. **每次只信分量表**：v7→v8 从 89.25 掉到 88.2、v9 ink_cov 从 0.9915 降到 0.919 但 SSIM/edge F1 升高 → composite 90.53，说明**单看一项或单看总分都会误判**。同时看差异图（`diff_v*_blend.png`）。
5. **两把尺子**：外观用 `figure_similarity.py` 的五项 composite（先跑 `--selftest` PASS 再信）；曲线保真用 `sim_metrics_v2.py` 的 `compare_curves`（逐列取中心线，报 n_cols / mae_px / max_abs_err_px / R²）。fig20 v10：R² 0.9994/0.9995/0.9996/0.9999，MAE 1.08/1.09/1.21/1.34 px，最大误差 11.0 px（第 2 条，如实报告）。
6. **停止条件**：目标期刊有硬指标（尺寸/字号/分辨率）或肉眼已无可辨差异、且分量稳定；不要无限刷分。

**度量骗分警示（实测）**：整图灰度 SSIM 会给空白图 0.9306（自验合成样本）或 0.8178（fig20 ref）的高分——绝不能单独用；v2 composite 下空白图 0.1342。composite 是工程代理指标，不等同人眼，也不跨图比较（QA：同 ref 半幅平移仍 62.62%）。

## 4. 两引擎实测能力与坑（必读）

### MATLAB 引擎（`MATLAB使用/paper_figure_matlab.py`）

- 图型 `--type`（`--help` 实测）：`line, bar, scatter, line_symbol, area, stem, box, hist, heatmap, subplots`（`subplots` 用 `--spec`；`errorbar` 不在 choices，误差棒走误差列或 spec 的 `err`）。
- 关键参数：`--data/--spec --x --y --xlabel --ylabel --title --legend --style acad|default|origin --venue zh-journal|ieee-tran|ieee-access|none --layout single|double --width-cm --height-cm --xlim --ylim --logx --logy --grid --error auto|none --matrix-csv --xlabels --ylabels --bins --dpi --formats --outdir --stem --matlab --timeout`。
- venue 默认（`VENUE`）：zh-journal 宽 8.0cm 字号 8.5 线 0.9；ieee-tran 8.89/8.0/0.75；ieee-access 8.51/8.0/0.75；none 12.0/10.0/1.0；`--layout double` 宽=宽×2+0.4cm。
- 坑：① acad 样式必须显式设 axes Position 防 300 dpi 裁切（`[0.135 0.165 0.835 0.79]` 已写进引擎，README §6）；② bar 数据要列向量 `y0(:)`（已修）；③ heatmap 矩阵 CSV 带表头要跳非数值行（已做）；④ `exportgraphics` 会 tight 裁白边——要保住画布留白时在生成的 `.m` 里改用 `print -dpng -r300` / `print -dpdf -painters`（fig20 v4 起，输出稳定 2972×2554）；⑤ v1 默认色序是新版 gem（R2025b 实测前 4 色 `#1171BE #DD5400 #EDB120 #8516D1`），要旧版四色需显式 `oldColors=[0 0.4470 0.7410; 0.8500 0.3250 0.0980; 0.9290 0.6940 0.1250; 0.4940 0.1840 0.5560]`（那是 R2014b–R2024b 的默认色序，**不是** R2014b 之前的；R2025a 起 gem 又微调，官方 `colororder` 文档/R2025a 发行说明）；⑥ 注释可能滞后于代码（v10 头注释写 title 22，实际代码 19）——以代码为准。

### Origin 引擎（`origin使用/paper_figure_origin.py`）

- 图型（`--help` 实测）：`line(200), scatter(201), line_symbol(202), bar(203), area(204), box(206)`；参数 `--csv --x --y --xlabel --ylabel --title --legend --style acad|origin --xlim --ylim --logx --logy --line-width --grid --no-legend --formats --progid --outdir --stem`。
- 实测可用：`newbook` 建表、`wks.ncols`、`col(i)={...}` 填数、`plotxy` 六种码、轴范围 `layer.x/y.from/to`、对数 `layer.x/y.type=2`、`xb.text$/yl.text$` 标签（中文可出）、`legend.text$` 多行、`set %C -w` 线宽、`layer.x/y.grid.show=3` 网格、`expGraph type:=pdf|png` 导出。
- 坑：① **图例换行**必须用真实 CRLF，不能写字面 `\n`（脚本 `||` 已转 CRLF）；② **`--width-cm/--height-cm` 未验证成功**：`page.width=12` 导出 PNG 只有 6×5 px（废图），脚本现不发送、只在 meta.warnings 记未应用——要物理尺寸请用 GUI/模板或改走 MATLAB；③ `col(1)={...}` 只接受数值数组，NaN 传字符串会失败；④ 误差棒、多 Y 轴、多面板、参考线、自定义符号**未逐项验证**；⑤ 列名 `col(2).lname$` 用 Execute 返回 False，脚本改用显式 `legend.text$`；⑥ 脚本不关闭 Origin 实例，隐藏进程留由使用者管理；⑦ 首次 Dispatch 约 11 s。
- 用法提醒：`--legend` 含 `\l(1)` 反斜杠，Windows 命令行建议用 Python `-c "import sys,runpy; sys.argv=[...]; runpy.run_path(...)"` 或在 Python 里调，或干脆不传（多序列自动用列名，实测可出两行图例）。

### 通用

- 调用解释器：MATLAB 引擎用任意 Python 3（`MATLAB_EXE` 指定 matlab）；Origin 用带 `pywin32` 的 Python（`WIN32_PY` 或当前解释器）。
- 输出目录用 `--outdir` 指到任务目录；MATLAB/Origin 自己写的缓存属软件行为，不主动去改它。

## 5. 少提示词模板（精简版，完整 8 条见 08 §9）

**最小输入 7 件套**：数据文件 + x 列 + y 列 + 图型 + 两轴标题（含单位）+ 图例名 + 风格/期刊/导出格式。

1. **MATLAB 折线**：`用 MATLAB 画折线：数据 <csv>，x=<列>，y=<列1>,<列2>，轴 "<x>" / "<y>"，图例 "<名1>,<名2>"，风格 acad，venue ieee-tran，single，导出 pdf+png 到 <out>/<stem>。`
2. **MATLAB 误差棒**：`用 MATLAB 画 <图型>：数据 <csv>，x=<列>，y=<列>，误差列 <y>_sd，--error auto，风格 acad，single，导出 pdf+png；图注写 "mean ± SD, n=<n>"。`
3. **MATLAB 多面板**：`用 MATLAB 按 spec 画 2×2 面板：<每 panel 一句：位置、x、y、图型、轴标题>；共享 <xlim/ylim>；面板标题 "(a) <阶段>"；色板 Okabe-Ito；导出 pdf+png。`
4. **MATLAB 对数轴**：`用 MATLAB 画折线：x=SNR(dB)，y=<BLER 列>，--logy，轴 "SNR (dB)" / "BLER"，ylim <1e-6,1>，只标 10^n 主刻度，图例 "<方案>"，风格 acad，导出 pdf+png。`
5. **MATLAB 箱线/直方/热图**：`用 MATLAB 画 <box|hist|heatmap>：数据 <csv 或矩阵 csv>，<轴标题>，风格 acad，导出 pdf+png。`
6. **Origin 折线**：`用 Origin 画折线：数据 <csv>，x=<列>，y=<列1>,<列2>，轴 "<x>" / "<y>"，图例 "<名1>||<名2>"，--xlim / --ylim 如需要，导出 pdf+png。`
7. **Origin 复杂版式（GUI）**：`Origin 桥不支持 <误差棒/参考线/多面板>：用带 pywin32 的 Python 起 COM 数据表后在 Origin GUI 用 <模板.otp> 设置并导出 pdf+png。`
8. **仿制校准**：`以 <ref.png> 为参考用 MATLAB 复刻：数据 <csv>，先量参考图轴框/刻度/字号/线宽/色值写进 <repro.m>；每轮导出后用 figure_similarity.py 量五项分量，每版只改一处并记 sim_v*.json；曲线保真用 sim_metrics_v2.py 的 compare_curves。`

## 6. 必守规则

1. **不编数据**：不造数据点、不造误差棒、不造 n（`figure_rules.json` `no.fabricated_data`）；单次确定性仿真不画误差棒，但图注写「仿真/单次」。反演数据必须标明来源与用途。
2. **轴与单位**：两轴写「量 / 单位」；柱状图 y 从 0；截断轴显式标注；对数轴只标 `10^n` 主刻度；轴上限按数据与刻度回归算，不凭印象（fig20 实测 65 不是 62）。
3. **误差棒与统计**：图注写清 n、误差棒含义（SD/SEM/CI）、中心量；箱线图定义箱/须/分位；n<3 不推导统计量。
4. **颜色与可辨性**：默认 Okabe-Ito 8 色（`#0072B2 #E69F00 #009E73 #CC79A7 #56B4E9 #D55E00 #F0E442 #000000`），避免红绿同用与 jet/rainbow；线型+标记双编码；同一含义全文同色、≤6 色、灰度可辨。
5. **版式**：图题在图下、表题在表上；图内不放图号/图题；单栏 ≤ 版心一半、跨栏才通栏；字号按最终印刷尺寸（期刊常见 8pt）；面板标 `(a)(b)` 且图注逐项说明。
6. **图例不压数据、文字不重叠、缩到最终尺寸可读**；需要时手动设 `legend Position`（fig20 `[0.7108 0.7160 0.2524 0.1750]`）。
7. **导出**：主图优先矢量 PDF；PNG 按 dpi（300 起，IEEE 线图可 600）；不用截图当主图；需保留画布留白用 `print` 而非 `exportgraphics`，并核对输出像素尺寸。
8. **可复现**：每张图留数据 + 脚本（.m 或 .origin.meta.json）+ meta；文件头注释不可信时以代码为准。
9. **诚实**：composite 是工程代理指标；文档里的每个数字能点回源；没实测的能力写「未验证」。
10. **产物落任务目录**：新建产物用 `--outdir` 落到明确位置；MATLAB/Origin 自己写的缓存属软件行为，不主动改它。

## 7. 常见反模式（速查）

- 把整图 SSIM 或单个指标当「像不像」的结论 → 用五分量 + 差异图。
- 一次改多个参数再量 → 分不清是哪一项的贡献；每版只改一处（fig20 就是这么走出来的）。
- 用 `exportgraphics` 后不量尺寸 → 画布被 tight 裁掉而不自知（951×817 → 891×803）。
- 把度量用缩图 `*_951.png` 当交付件 → 交付用原生 2972×2554 PNG 与矢量 PDF。
- 在新论文里照抄 fig20 的 22.5pt/线宽 1.9 → 那是 951×817 px 仿图参数，不是期刊字号。
- 拷贝旧 MATLAB 色板还写「R2014b 之前的默认色」→ 事实是 R2014b–R2024b 的默认色序（见 08 §3.2）。
- 让 Origin 桥发 `page.width/height` → 6×5 px 废图；图例写 `\n` → 竖排/截断。
- 拿 Origin 默认版式仿 MATLAB 风格原图的 44.0/45.37 当「Origin 出图差」→ 比的是版式差异，不是质量。
- 只给「画个好看的图」不给轴/单位/图例 → 模型只能猜；最小输入 7 件套给全，其余走默认。

## 8. 配套文件

- `references/cheatsheet.md`：两引擎命令、参数、实测图型/坑、度量脚本用法、交付清单一页速查。
- 包内：`MATLAB使用/README.md`、`origin使用/README.md`、`MATLAB使用/figure_similarity.py`、`specs/figure_rules.json`、`knowledge/08`、`knowledge/10`、`knowledge/11`。`sim_metrics_v2.py` 是作者实验脚本，不在本包内；用 `figure_similarity.py` 做外观度量，曲线保真请自写 `compare_curves` 或按 knowledge/08 的公式核对。
- 许可：MATLAB 与 Origin 均为商业软件，需使用者自行安装并取得授权；本 skill 不提供安装包或授权。

- **Origin 断轴坑（2026-12-24 实测）**：只设 `layer.x.breaks.enable=1; count=1; break1.from/to` 返回 OK 但图不变（diff=0）；**还要 `layer.x.breaks.symbol=1;`（可加 `half=5`）**才渲染断号。
- **Origin 双 Y 坑（2026-12-24 实测）**：`layer.y2.showaxes=3` 只开右轴显示（标度仍跟左轴）；`layer.y2.type=2` 不是双 Y（实测被搞成对数混合），别抄。要双 Y 用双图层或模板；MATLAB 用 `yyaxis left/right` 一条命令即可。
- **MATLAB 导出选择（2026-12-24 实测）**：`print -dpng -r300` 1200×900（保白边）；`exportgraphics` 1170×880（tight 裁边）；EPS/PDF 用 `-painters` 或 `ContentType vector`。

- **自动矢量重绘的 10 条根因（2026-12-24，168 张实测，全部体现在 `通用学术插件包/MATLAB使用/auto_redraw.py`）**：
  1. **零面积线段**：PyMuPDF `Rect.intersects()` 对 height=0/width=0 的纯水平/垂直线段恒 False → 抽取器第一行 `if not r.intersects(rect): continue` 会把整条线跳过；要加 `is_line` 分支（按坐标判断）。
  2. **子路径被首尾相接**：一条 drawing 里多条互不相连的线段用 `path_points` 拼成一条折线 → 出现斜线伪影；要拆 `path_points_split`。
  3. **dashes 丢失**：`get_drawings()` 的 `dashes` 字段没读 → 虚线全变实线；matplotlib 式 dash 格式 `[on,off]` 在 MATLAB 只能用 `- -- : -. none` 五种 LineStyle（写 `dashdot` 会报错）。
  4. **小描边标记**：`type='s'`、items≥4、≤12pt、近正方形的彩色小图形（红色圆点数据标记）被 curves 分支 `width>10` 过滤掉；要在 markers 里画实心圆。
  5. **嵌入位图**：22/168 张图含位图（彩色背景带/热图底图）；`geom` 的 `images` 要记 xref、导出 PNG、`make_m` 用 `image([x0 x1],[y0 y1],imread(...))` 贴回。**踩坑**：`imread(png,'BackgroundColor',[1 1 1])` 对灰度/调色板 PNG 报 `Invalid background color specification`（去掉该参）；`Separation(DeviceCMYK,Black)` 灰度位图 `Pixmap.save` 写出 0 字节 → 用 `fitz.Pixmap(fitz.csRGB, pix)` 转 RGB 再存。
  6. **微点线网格过黑**：PDF 里 `color=(0,0,0)`、`width≈0.2pt`、`dashes=[0.3,2.5]` 的点线网格抗锯齿后是浅灰；照源色画会变成粗黑棋盘格 → `make_m` 加 `dash_light`（颜色向白混合 α∈{0.55,0.75}，逐图择优；**segs 与 curves 两个分支都要应用**）。
  7. **极平坦曲线**：`height>4` 的曲线过滤会丢掉高 0.9~3.6pt 的近水平彩色曲线（151 的 75 条）→ 放宽到 `height>0.5`（但会让 19/27 张变差，需逐图择优）。
  8. **fill 路径内多字形**：一条 `type='f'` 路径里常含多个独立字形轮廓（子路径）→ 用 `path_points` 拼成一条折线再 `patch` 会互相覆盖成乱码；`path_points_split` 每个子路径单独成 rect（150/168 张变化，逐图择优：140 80.61→91.80、149 94.28→98.11、2 94.13→97.15）。
  9. **旋转文字整行重画**：`get_text('dict')` 丢 `line.dir`，旋转 90° 的纵轴标签被横排画出 → 用 `rawdict`：`line.dir` 非水平时**整行合并成一个 text**（如 `'Recognition accuracy/%'`）、锚点取行 bbox 中心、`make_m` 用 `HorizontalAlignment','center','VerticalAlignment','middle','Rotation',rot`（rot=90 正确）；**逐 span 拆开再加 top 锚点必然重叠**（v35 教训）。
  10. **合并刻度 span**：`get_text('dict')` 会把多个刻度挤成一个 span（如 `'0−16 −14 −12 −10'`，其中 `'0'` 的 y 中心属于 y 轴、其余属于 x 轴）→ 用 `rawdict` 按字符 y 中心聚类（容差 0.25×size）再按 x 间隙 0.45×size 切分。
  - **贝塞尔等值线（v39）**：PDF 里一条等值线常被拆成多段含贝塞尔段（item 'c'）的描边、items 只有 2~3 或宽<10pt，老条件 `items>=4 且 width>10` 会把它们全过滤 → 曲线条件加「含 c 且 items>=2、(w>10 or h>10)」（50 的 iso-F 绿色曲线 7→18 条，50 88.33→88.99、51 89.91→90.38）。
- **clip path（面板裁剪，v40）**：PDF 里跨面板的长曲线常被 clip path 裁到面板内（extended drawings 的 `type='clip'` 带 `scissor`）；只读 `get_drawings()` 会画成跨 3 个面板的长线 → 迭代 extended drawings 跟踪 clip（**按 level 作用域**：clip level L 作用于 level L+1 的 drawing）、按 scissor 裁剪曲线；146/147 87.46→96.02。
- **嵌图 file/xref（v42）**：新一版几何抽取可能只记 xref 不记 file → 渲染端只画带 file 的会静默丢全部嵌图（102 的 MQTT 设备图标）；要按 xref 回查旧几何的 file 映射，且确认 fallback 代码里 `import json` 在（否则 `except Exception` 静默吞掉 NameError）。
- **scissor 在 rect 外（v44）**：clip scissor 与目标 rect 不相交的 drawing 在目标区不可见，但 d[rect].intersects(rect) 仍为 True → 被抽入并画出画布外（34 有 59 个 y>H 的 rect）；迭代 extended drawings 时 `if _clip_cur 不与 rect 相交: continue`（34 90.01→97.29、122 95.61→96.94）。
- **画布 W/H 与参考 PNG 差 1~2px（v46）**：geom 的 W/H 由 rect×200/72 取整，166/168 张比 ref PNG 小 1~2px → MATLAB 输出被 figure_similarity resize 到 ref 尺寸扣分；把 W/H 设为 ref 的精确像素尺寸再建 figure（38 张提升：58 92.58→96.29、66→95.54、43→95.94；≥95 74→82、中位 94.80→94.95）。
- **文字颜色丢失（v52）**：rawdict 抽 text 只记 text/x/y/size、没记 span color，make_m 又硬编码 `Color [0 0 0]` → 102/168 张有非黑文字颜色（32 张可见非黑：灰刻度 0x595959、蓝字 0x138ada、红注 0xc2424f）；extract 记 color、make_m 按原色渲染 → 109 97.19→98.14、142→96.80、141→95.69（28 张变差回落）。
- **脚本名**：MATLAB `run('59.m')` 会报 `fig 无法识别`（数字开头的文件名不是合法标识符）→ 改名 `r59.m`。
  - **运行完清进程**：`-batch` 跑完 `tasklist | grep -i matlab` 查残留——曾遗留 190 个 `MATLABWindow.exe`（17 GB）致 OOM。

## 权威规范速查（2026-12-24 第 95 轮广查；详版 `通用学术插件包/knowledge/11-MATLAB与Origin学术制图权威规范学习.md`）

- **为什么默认样式有「AI 味」**：MATLAB 默认 `LineWidth` 0.5 pt、`MarkerSize` 6、`FontSize` 10，缩到 3.3 in 栏宽后约 4.7 pt（低于 6–8 pt 下限）；Origin **2025b 起默认变成**宽页面、小边距、出现图层框、轴线变粗、刻度重叠自动转 45°（Reset → Reset All to Classic 可恢复）。默认色图 R2014b 前是 jet（不感知均匀），之后 parula；默认色序 R2014b 7 色、R2025a 浅色主题 "gem"。
- **期刊硬数字**：Elsevier 正文 7 pt（上下标≥6 pt）、30/90/140/190 mm 栏宽、300/500/1000 dpi（半色调/组合/线条图）；Nature 89/183 mm（1.5 栏 120–136 mm）、无衬线 Helvetica/Arial、分图 8 pt 粗体 a,b,c、矢量 EPS/PDF、照片 TIFF≥300 dpi；Springer 线宽 ≥0.1 mm（0.3 pt）、线图位图≥1200 dpi、字体嵌入。
- **国标/行标**：GB/T 7713.2—2022 学术论文编写规则（图号阿拉伯连续、图题居中下方、纵标目自下而上、"量的符号或名称/单位符号"如 c_B/(mol/L)、单位正体且数值与单位间留空）；CY/T 171—2019 学术出版规范 插图（图号图题图注构成、图例系统完备一致、指引线不得相交只可折一次、坐标轴标目标值原点完整——有标值时原点用 0/实际值且不宜画箭头）；GB/T 4457.4—2002 机械制图图线（粗:细=2:1）；GB/T 4728 电气图形符号（等同 IEC 60617）；参考文献 GB/T 7714-2015 已被 **GB/T 7714-2025** 代替（2026-07-01 实施）。**没有专门的「科研绘图 GB」**——数据图规范 = GB/T 7713.2 + CY/T 171 + 期刊/学校格式。
- **实操参数（推荐）**：先定最终物理尺寸再定字号线宽（`exportgraphics(...,'Width',w,'Height',h,'Units','inches')` R2025a+，别让 LaTeX 二次缩放）；英文全图 Arial（`fontname(fig,"Arial")`），中文宋体/黑体；字号层级≤3 种、全图最小 6–8 pt（中文高校常用五号=10.5 pt 或 9–10.5 pt）；数据线 1.2–1.5 pt、轴 0.75–1 pt、网格 0.25–0.5 pt 浅灰点线（或不要网格）；刻度朝内、主刻度 4–8；框封闭（部分学校要求无框——按投稿指南）；≤6 色、Okabe–Ito 色盲友好、红绿不配对、灰度可分辨、连续量 parula/sky/gray 不用 jet；图例无框不挡数据；多面板 tiledlayout + (a)(b)(c) 位置一致、字体线宽统一；导出矢量 PDF（字体嵌入）/ 线图 1000–1200 dpi 位图。
- **博士/卓越工程师做法**：博士 = 学校模板（字号 9–10.5 pt、图题下方、编号按章或全文连续）叠加期刊要求；卓越工程师（工程类硕博士以实践成果申请学位，2025 年多校办法/指南）技术报告与实物/软件/标准一并提交，图形同样受 GB/T 7713.2 + CY/T 171 约束，电气图走 GB/T 4728、机械图走 GB/T 4457.4；无专门「卓越工程师绘图标准」。
- **出图后自检**：字号是否 ≥8（缩版后）、线宽 ≥0.3 pt、≤6 色、灰度可读、有单位、有 n/误差说明、图题格式、全图字体统一、导出尺寸=最终尺寸。
