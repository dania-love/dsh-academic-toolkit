# dsh-academic-toolkit

> 中文 | [English](#english)

**论文写作通用学术插件包** — 面向任意能读文件的 AI Agent 的学术写作、排版、配图与投稿自查知识包。不依赖特定 Agent 平台，可直接作为 skill 加载，也可作为纯文档/脚本库使用。

## 一、包里有什么

- **知识库 `knowledge/`**（11 篇）：论文排布格式、题目/摘要/段落写法、生图与插图、生图技术工具链、外部检索、审计记录、软件与格式总览、**Origin/MATLAB 学术绘图通法与原理**（`knowledge/08-Origin-MATLAB-学术绘图通法与原理.md`，2026-12-23 新增：为什么这样采数据/定坐标/选色彩/选图型，对照·枚举·递进排版，去噪与图内严谨度，去 AI 味自检，少提示词模板；由熟练度实验实测数据支撑）、**熟练度实验记录**（`knowledge/09-熟练度实验记录-Origin-MATLAB.md`：全量 995 篇清点统计、7 张仿制图分层指标、引擎迁移升级、独立验收；`experiments-summary/` 属作者本地实验记录，不随公开仓库分发）。 **进阶成图：外部检索与本机实测**（`knowledge/10-Origin-MATLAB进阶成图-外部检索与实测.md`，2026-12-24：CSDN/OriginLab/MathWorks/GitHub 的 11 条经验 + 本机实测的 Origin 断轴充分条件 `breaks.symbol=1`、`y2.type=2` 不是双 Y、MATLAB print -r300 1200×900 vs exportgraphics 1170×880、EPS/PDF 矢量导出）。
- **机读规则 `specs/`**：`format_presets.json`（zh-journal / ieee-tran / ieee-access 三套排版预设）、`journal_profiles.json`（期刊画像）、`writing_rules.json`（题目/摘要/引言/方法/实验/结论可执行规则，含创新点与研究逻辑总则）、`figure_rules.json`（13 类图型、图题、字号、误差棒、版面、来源与许可）。
- **模板 `templates/`**：`paper-ieee.tex`（可编译 LaTeX 模板）、`paper-zh.md`（中文期刊 Word 骨架）、`prompt-pack.md`、`figure-caption-guide.md`。
- **可执行脚本 `scripts/`**：`paper_figure.py`（CSV → 出版级数据图：PDF/PNG/CSV/meta）、`paper_docx.py`（JSON → docx 样式驱动排版）、`paper_figure_origin.py`（Origin 2026 COM 出图）、`paper_figure_matlab.py`（MATLAB R2025b -batch 出图）。
- **MCP server `mcp/`**：`mcp/server.py`（纯 Python 标准库，MCP over stdio），把 MATLAB/Origin 出图、相似度度量、论文 docx 生成封装成 5 个结构化工具，供任何支持 MCP 的客户端调用；详见 `mcp/README.md`。
- **学术 skills 分支 `skills/`**（25 本）：论文母树干、检索、引用、精读、排版、成图、流程图、框图、OCR、写作等（含 2026-12-24 新增的 `origin-matlab-figure-craft`）。

> 本地语料索引 `datasets/`、实验收尾记录 `experiments-summary/` 为作者机器上的本地资料，不随公开仓库分发；语料统计结论保留在 `knowledge/` 与 `specs/` 中。

## 二、依赖与出图插件

### 运行环境
- **Python**：`scripts/paper_figure.py` 依赖 `numpy`、`matplotlib`、`Pillow`；`scripts/paper_docx.py` 依赖 `python-docx`。
- **字体**：中文图默认用 `msyh`（微软雅黑），英文用 Times New Roman / SimSun 等（由 `--lang` / `--font` 指定）；缺字体时按脚本回退。
- **LaTeX**：`templates/paper-ieee.tex` 用 `pdflatex` 编译；需要 `article`、`geometry`、`times`、`amsmath`、`amssymb`、`graphicx`、`booktabs`、`fancyhdr`、`caption`、`hyperref` 等宏包（TeX Live / MiKTeX 均可）。

### 专业成图软件（MATLAB / Origin / Blender 等）

本包**不内置** MATLAB、Origin、Blender 等专业成图软件，也不提供安装包或授权。若要使用它们成图，须：
1. **自行安装并授权**对应软件及其依赖（如 MATLAB 运行环境、Origin、Blender 等）；
2. **给 DSH 提供可调用接口**（例如 CLI / Python 脚本 / MCP / DSH 插件桥接），使 DSH 能调用该软件并取回产物路径；
3. **引擎路由**：如果运行环境已安装并接入 **MATLAB**（`MATLAB使用/paper_figure_matlab.py`；MATLAB 可执行文件由 `MATLAB_EXE` 或 `--matlab` 指定，默认 PATH 里的 matlab）或 **Origin**（`origin使用/paper_figure_origin.py`；COM，需带 pywin32 的 Python，可用 `WIN32_PY` 指定），科研/学术成图在用户没有点名其他软件时默认优先它们（MATLAB 首选；要 Origin 版式/模板/工程文件时用 Origin）。用户明确点名 matplotlib/Python，或两引擎不可用/未接入时，回落 `scripts/paper_figure.py` 并在交付里写明原因。Pillow 只画示意图，不冒充数据图。`origin_style.py` 只是 matplotlib 仿版式，不是 Origin 导出，不得拿它冒充 Origin；需要 Origin 版式优先用 MATLAB `--style origin` 或 Origin COM。

> **作者环境实测记录（2026-12-23，仅供参考，不构成对第三方环境的保证）**：作者机器上装过 Origin 2026（COM `Origin.ApplicationSI`）与 MATLAB R2025b（`-batch`）；两条桥接脚本 `origin使用/paper_figure_origin.py` 与 `MATLAB使用/paper_figure_matlab.py` 能把数据列导出为 PDF/PNG（默认模板；期刊版式参数未逐项适配，详见 `knowledge/10` 与 skill `origin-matlab-figure-craft`）。不同机器的软件版本/安装路径/许可请按实际环境调整（`MATLAB_EXE`、`WIN32_PY`）。

### 出图相关 skills / 插件
| 名称 | 作用 |
|---|---|
| `whale-girl-academic-figures` | 学术成图规范：数据图/示意图的选型、坐标轴量纲、误差棒、样本量、色盲友好配色、300 dpi、CSV 复现 |
| `origin-matlab-figure-craft` | **少提示词调度 Origin 2026 / MATLAB R2025b 画精确复杂学术图**：选引擎路由、数据→图→度量→交付工作流、像素校准迭代法、度量防骗分、两引擎实测能力与坑、必守规则与反模式（2026-12-23 新增；配套 `knowledge/08`） |
| `chart-type-chooser` | 先看数据能支撑什么结论，再选图型（约 70 种图型、候选图型与反模式） |
| `nature-figure-production` | Nature 系投稿级出图与多面板排版、配色、落版字号、矢量导出 |
| `whale-girl-block-diagram` | 工程/业务流程框图、软件分层、硬件框图（脚本 `engdiagram.py`） |
| `standard-flowchart` / `flowchart-draw` | 标准流程图（mermaid 语法、符号与版式规范） |
| `whale-girl-office-beautify`、`office*` | Word/PPT/Excel 排版与生成（配合 `paper_docx.py` / python-docx 使用） |

> 依赖关系：**`paper_figure.py` 本身只依赖 Python + numpy/matplotlib/Pillow**，不依赖任何 DSH 插件；上表是配套的出图 skill/插件，其中 `chart-type-chooser`、`nature-figure-production`、`office*` 为宿主自带的原生 skills，其余在本包 `skills/` 下提供副本。

## 三、兼容的出图样式

`scripts/paper_figure.py`（`--help` 可查全部参数）支持：

- **图型**：`line` / `bar` / `scatter` / `box`
- **版面预设 `--venue`**：`zh-journal`、`ieee-tran`、`ieee-access`（`ieee` 是 `ieee-tran` 的别名；`none` 无预设；`nature` 仅为参考、不是三套正式预设之一）
- **布局**：`--layout single|double`；默认图宽按 venue 取（zh-journal 8.0 cm / ieee-tran 8.89 cm / ieee-access 8.51 cm / none 8.6 cm），高默认 6.0 cm
- **输出格式**：`pdf,png`（默认）、`eps`、`svg`、`tif/tiff`；`--dpi` 默认 300（IEEE 线图可 600）
- **字体与语言**：`--lang auto|zh|en`、`--font`；字号 `--font-size`（默认按 venue）
- **风格开关**：`--spines open|box`、`--grid off|on`、`--tick-dir in|out`、`--logx/--logy`、`--error auto|none`（自动读取 `<y>_sd/_sem/_ci95/_err/_errlo/_errhi`）、`--legend`、`--markers`、`--rotate-xtick`、`--xlim/--ylim`
- **来源/许可/披露**：`--source-type self_data|self_drawn|adapted|reprinted|ai_assisted|ai_generated`，`--license-ref`、`--permission-ref`、`--original-ref`、`--ai-disclosure`、`--asserted-by`
- **Origin 版式**：要 Origin 版式/模板/工程文件时用 `origin使用/paper_figure_origin.py`（Origin 2026 COM）或 `MATLAB使用/paper_figure_matlab.py --style origin`（MATLAB 仿 Origin 版式，meta 必须如实记引擎）；`origin_style.py`（本地如有）只是 matplotlib 仿版式，不是 Origin 本体、不是默认路线、不得冒充 Origin 导出。
- 详细规则（13 类图型、图题位置、字号/线宽、误差棒与样本量、图号引用、许可）见 `specs/figure_rules.json`。

## 四、论文规范与 LaTeX / Word

- **可执行写作规则 `specs/writing_rules.json`**：覆盖题目、摘要、关键词、引言、方法、实验、结论；包含**研究逻辑总则**——创新点（理论价值或应用价值）、先背景与理论基础、研究型论文「真问题→现有研究不足→本文解决什么→方法/实现→创新点」、综述「基础理论→数据收集与证据支持→总结/创新点」。
- **排版预设 `specs/format_presets.json`**：`zh-journal`（中文期刊）、`ieee-tran`（IEEE Transactions）、`ieee-access`（IEEE Access 双栏）三套；`specs/journal_profiles.json` 提供 9 个期刊的实测画像。
- **LaTeX 模板 `templates/paper-ieee.tex`**：IEEE Transactions 风格可编译骨架，按实测参数设置：`letterpaper`、双栏、10pt、左右边距 48pt、上下 54/42pt、栏距 12pt、Times、三线表（booktabs）、图题在下/表题在上、公式编号右对齐；用 `pdflatex` 编译。模板用标准 `article + geometry` 复现实测参数（不依赖 `IEEEtran.cls`），正式投稿请换成目标期刊官方 `IEEEtran` 模板并参考测得的数值。
- **Word 路线**：`templates/paper-zh.md` 提供中文期刊骨架；`scripts/paper_docx.py` 用样式驱动（JSON 输入 → docx，含标题、图题/表题、双栏、三线表、页码），避免手工改崩排版。
- **图/表规范**：图题、表题、字号、图宽、误差棒、图号引用；流程图走 mermaid/archify，复杂图优先 archify。

## 五、快速开始

```bash
# 1) Agent 使用：先读 AGENT_BOOTSTRAP.md 与 SKILL.md
# 2) 数据图：如已接入 MATLAB/Origin 则优先（见 MATLAB使用/README.md、origin使用/README.md 与 knowledge/08）；否则用 paper_figure.py 回落
#    （MATLAB/Origin 入口在 MATLAB使用/、origin使用/；需环境有对应软件）
python scripts/paper_figure.py --csv data.csv --venue ieee-tran --type line --formats pdf,png
# 3) Word
python scripts/paper_docx.py --help
# 4) LaTeX
pdflatex templates/paper-ieee.tex
```

### MCP（dsh-academic-mcp）

`mcp/server.py` 是零第三方依赖的 MCP over stdio 服务器，提供 5 个工具：`academic_engines_status`（引擎可用性预检）、`academic_figure_matlab`（MATLAB 结构化出图，默认返回 PNG 预览图片块）、`academic_figure_origin`（Origin COM 出图）、`academic_figure_similarity`（两图复合相似度）、`academic_docx`（JSON → 论文 docx）。协议级自测：`python mcp/test_mcp.py`。工具参数、环境变量、MCP 客户端配置片段（含 DSH 配置型 bundle 写法）与作者环境实测耗时见 `mcp/README.md`。

## 六、自检与依据

- `specs/writing_rules.json` 的每条规则带 `id`、`severity`、`evidence.kind`（实测快照 / 规范条款 / 经验归纳）。
- `specs/figure_rules.json` 含 `script_contract` 与 `script_boundaries`：明确脚本当前能力与缺口，不把“参考样式”说成“已完全支持”。
- `manifest.json` 记录随包文件的 bytes 与 sha256（前 16 位），用于校验完整性。
- 开源版已清理作者本机路径与账号（统一替换为占位路径），本地语料清单未入库。

## 七、许可

Apache-2.0，见 `LICENSE`。Copyright 2026 dania-love。

---

## English

**Academic writing toolkit** — a platform-neutral knowledge package for AI agents that write, format, illustrate and self-check academic papers. Works as a skill or as plain docs + scripts.

### Contents
`knowledge/` (11 documents), `specs/` (machine-readable rules: `format_presets.json`, `journal_profiles.json`, `writing_rules.json`, `figure_rules.json`), `templates/` (LaTeX, Word, prompts, figure-caption guide), `scripts/` (`paper_figure.py`, `paper_docx.py`, plus thin compatibility shims for the MATLAB/Origin entry points; real implementations live in `MATLAB使用/` and `origin使用/`), `mcp/` (`server.py`, a stdlib-only MCP over stdio server with 5 tools, plus `test_mcp.py` self-test and README), and 25 academic skills under `skills/`.

### Dependencies & figure skills
- Python packages: `numpy`, `matplotlib`, `Pillow` for `paper_figure.py`; `python-docx` for `paper_docx.py`.
- LaTeX (TeX Live / MiKTeX) for `templates/paper-ieee.tex`.

### Professional figure software (MATLAB / Origin / Blender, etc.)
This package does **not** bundle MATLAB, Origin, Blender or other professional plotting/figure software, nor their installers or licences. To use them you must:
1. **Install and license them yourself**, together with their dependencies (MATLAB runtime, Origin, Blender, etc.);
2. **Provide a callable interface to DSH** (CLI / Python script / MCP / DSH plugin bridge) so DSH can invoke the software and retrieve output paths;
3. **Engine routing (when the environment provides MATLAB/Origin):** research/academic data figures default to **MATLAB (preferred) or Origin** via `MATLAB使用/paper_figure_matlab.py` and `origin使用/paper_figure_origin.py`. Fall back to `scripts/paper_figure.py` when the user explicitly asks for matplotlib/Python, or when both engines are unavailable or not wired up; state the reason in the delivery. `origin_style.py` is only a matplotlib imitation, never an Origin export or the default.

> **Author-environment note (2026-12-23, for reference only)**: Origin 2026 (COM `Origin.ApplicationSI`) and MATLAB R2025b (`-batch`) were used on the author machine; the bridge scripts `origin使用/paper_figure_origin.py` and `MATLAB使用/paper_figure_matlab.py` exported real PDF/PNG (default templates; journal layout parameters not yet adapted). On other machines set `MATLAB_EXE` / `WIN32_PY` (or install pywin32) as needed.

- Companion figure skills: `origin-matlab-figure-craft`, `whale-girl-academic-figures`, `chart-type-chooser`, `nature-figure-production`, `whale-girl-block-diagram`, `standard-flowchart`, `flowchart-draw`, plus `office*` for document layout. `paper_figure.py` itself needs only Python + numpy/matplotlib/Pillow, no DSH plugin.

### Supported figure styles (`paper_figure.py`)
- Types: `line`, `bar`, `scatter`, `box`
- Venue presets: `zh-journal`, `ieee-tran`, `ieee-access` (`ieee` aliases `ieee-tran`; `none`; `nature` is reference-only)
- Layout `single|double`; formats `pdf,png,eps,svg,tif,tiff`; DPI 300 (600 for IEEE line art possible)
- Fonts/languages (`--lang`, `--font`, `--font-size`), axes/ticks/grid/spines/log scales, automatic error bars (`_sd/_sem/_ci95/_err/_errlo/_errhi`), legends, markers, provenance/licence/AI-disclosure flags.
- Origin-style output: use Origin 2026 COM (`origin使用/paper_figure_origin.py`) or MATLAB's `--style origin`; record the real engine in meta. `origin_style.py` is a matplotlib imitation, not Origin itself.
- Full rules: `specs/figure_rules.json`.

### Paper standards, LaTeX and Word
- `specs/writing_rules.json`: executable rules for title, abstract, keywords, introduction, methods, experiments, conclusion, including research-logic rules (innovation with theoretical or practical value; background/foundation first; problem → gap → solved problem → method/implementation → innovations; survey: foundations → data collection → summary/innovations).
- `specs/format_presets.json`: `zh-journal`, `ieee-tran`, `ieee-access`. `journal_profiles.json`: nine journal profiles.
- `templates/paper-ieee.tex`: compilable IEEE Transactions-style skeleton (letterpaper, two-column, 10pt, measured 48/48/54/42pt margins, 12pt columnsep, Times, booktabs, caption/hyperref); built with standard `article + geometry` because IEEEtran.cls was unavailable on the author machine; compile with `pdflatex`, and switch to the venue's official IEEEtran template for submission.
- Word: `templates/paper-zh.md` and style-driven `scripts/paper_docx.py` (JSON → docx).
- Tables/figures: captions, font sizes, widths, error bars, numbering; flowcharts via mermaid/archify.

### Quick start
```bash
python scripts/paper_figure.py --csv data.csv --venue ieee-tran --type line --formats pdf,png
python scripts/paper_docx.py --help
pdflatex templates/paper-ieee.tex
```

### MCP server (`dsh-academic-mcp`)
`mcp/server.py` exposes 5 tools over MCP stdio with no third-party Python dependencies: `academic_engines_status` (engine availability check), `academic_figure_matlab` (structured MATLAB figures; returns a PNG preview image block by default), `academic_figure_origin` (Origin COM figures), `academic_figure_similarity` (composite figure similarity), and `academic_docx` (JSON → paper docx). Run the protocol self-test with `python mcp/test_mcp.py`. See `mcp/README.md` for parameters, environment variables, client/DSH bundle snippets, and measured timings on the author environment.

### License
Apache-2.0. See `LICENSE`. Copyright 2026 dania-love.
