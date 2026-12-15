# dsh-academic-toolkit

> 中文 | [English](#english)

**论文写作通用学术插件包** — 面向任意能读文件的 AI Agent 的学术写作、排版、配图与投稿自查知识包。不依赖特定 Agent 平台，可直接作为 skill 加载，也可作为纯文档/脚本库使用。

## 一、包里有什么

- **知识库 `knowledge/`**（7 篇）：论文排布格式、题目/摘要/段落写法、生图与插图、生图技术工具链、外部检索、审计记录、软件与格式总览。
- **机读规则 `specs/`**：`format_presets.json`（zh-journal / ieee-tran / ieee-access 三套排版预设）、`journal_profiles.json`（期刊画像）、`writing_rules.json`（题目/摘要/引言/方法/实验/结论可执行规则，含创新点与研究逻辑总则）、`figure_rules.json`（13 类图型、图题、字号、误差棒、版面、来源与许可）。
- **模板 `templates/`**：`paper-ieee.tex`（可编译 LaTeX 模板）、`paper-zh.md`（中文期刊 Word 骨架）、`prompt-pack.md`、`figure-caption-guide.md`。
- **可执行脚本 `scripts/`**：`paper_figure.py`（CSV → 出版级数据图：PDF/PNG/CSV/meta）、`paper_docx.py`（JSON → docx 样式驱动排版）。
- **学术 skills 分支 `skills/`**（24 本）：论文母树干、检索、引用、精读、排版、成图、流程图、框图、OCR、写作等。

> 本地语料索引 `datasets/`（作者机器上的 PDF 清单与检索线索）不随公开仓库分发；语料统计结论保留在 `knowledge/` 与 `specs/` 中。

## 二、依赖与出图插件

### 运行环境
- **Python**：`scripts/paper_figure.py` 依赖 `numpy`、`matplotlib`、`Pillow`；`scripts/paper_docx.py` 依赖 `python-docx`。
- **字体**：中文图默认用 `msyh`（微软雅黑），英文用 Times New Roman / SimSun 等（由 `--lang` / `--font` 指定）；缺字体时按脚本回退。
- **LaTeX**：`templates/paper-ieee.tex` 用 `pdflatex` 编译；需要 `article`、`geometry`、`times`、`amsmath`、`amssymb`、`graphicx`、`booktabs`、`fancyhdr`、`caption`、`hyperref` 等宏包（TeX Live / MiKTeX 均可）。

### 专业成图软件（MATLAB / Origin / Blender 等）
本包**不内置** MATLAB、Origin、Blender 等专业成图软件，也不提供安装包或授权。若要使用它们成图，须：
1. **自行安装并授权**对应软件及其依赖（如 MATLAB 运行环境、Origin、Blender 等）；
2. **给 DSH 提供可调用接口**（例如 CLI / Python 脚本 / MCP / DSH 插件桥接），使 DSH 能调用该软件并取回产物路径；
3. 本包只提供论文规范与衔接约定；**未安装软件或未提供接口时，默认走 Python 路线**（`matplotlib` / `Pillow` / `scripts/paper_figure.py` 或 `origin_style.py` 的版式等价实现）。Pillow 画示意图、matplotlib 画数据图；Origin 软件本体需另行安装并接入，`origin_style.py` 只是 matplotlib 仿 Origin 版式，不是 Origin 本体。

### 出图相关 skills / 插件
| 名称 | 作用 |
|---|---|
| `whale-girl-academic-figures` | 学术成图规范：数据图/示意图的选型、坐标轴量纲、误差棒、样本量、色盲友好配色、300 dpi、CSV 复现 |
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
- **Origin 版式**：仅当目标期刊或使用者明确要求 Origin 版式时，用 `origin_style.py` 等价实现（白底、细黑边框、刻度朝内、无网格、Times New Roman/微软雅黑、300 dpi、CSV 可复现）
- 详细规则（13 类图型、图题位置、字号/线宽、误差棒与样本量、图号引用、许可）见 `specs/figure_rules.json`。

## 四、论文规范与 LaTeX / Word

- **可执行写作规则 `specs/writing_rules.json`**：覆盖题目、摘要、关键词、引言、方法、实验、结论；包含**研究逻辑总则**——创新点（理论价值或应用价值）、先背景与理论基础、研究型论文「真问题→现有研究不足→本文解决什么→方法/实现→创新点」、综述「基础理论→数据收集与证据支持→总结/创新点」。
- **排版预设 `specs/format_presets.json`**：`zh-journal`（中文期刊）、`ieee-tran`（IEEE Transactions）、`ieee-access`（IEEE Access 双栏）三套；`specs/journal_profiles.json` 提供 9 个期刊的实测画像。
- **LaTeX 模板 `templates/paper-ieee.tex`**：IEEE Transactions 风格可编译骨架，按实测参数设置：`letterpaper`、双栏、10pt、左右边距 48pt、上下 54/42pt、栏距 12pt、Times、三线表（booktabs）、图题在下/表题在上、公式编号右对齐；用 `pdflatex` 编译。模板用标准 `article + geometry` 复现实测参数（原机未装 IEEEtran.cls），正式投稿请换成目标期刊官方 `IEEEtran` 模板并参考测得的数值。
- **Word 路线**：`templates/paper-zh.md` 提供中文期刊骨架；`scripts/paper_docx.py` 用样式驱动（JSON 输入 → docx，含标题、图题/表题、双栏、三线表、页码），避免手工改崩排版。
- **图/表规范**：图题、表题、字号、图宽、误差棒、图号引用；流程图走 mermaid/archify，复杂图优先 archify。

## 五、快速开始

```bash
# 1) Agent 使用：先读 AGENT_BOOTSTRAP.md 与 SKILL.md
# 2) 数据图
python scripts/paper_figure.py --csv data.csv --venue ieee-tran --type line --formats pdf,png
# 3) Word
python scripts/paper_docx.py --help
# 4) LaTeX
pdflatex templates/paper-ieee.tex
```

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
`knowledge/` (7 deep-dive documents), `specs/` (machine-readable rules: `format_presets.json`, `journal_profiles.json`, `writing_rules.json`, `figure_rules.json`), `templates/` (LaTeX, Word, prompts, figure-caption guide), `scripts/` (`paper_figure.py`, `paper_docx.py`), and 24 academic skills under `skills/`.

### Dependencies & figure skills
- Python packages: `numpy`, `matplotlib`, `Pillow` for `paper_figure.py`; `python-docx` for `paper_docx.py`.
- LaTeX (TeX Live / MiKTeX) for `templates/paper-ieee.tex`.

### Professional figure software (MATLAB / Origin / Blender, etc.)
This package does **not** bundle MATLAB, Origin, Blender or other professional plotting/figure software, nor their installers or licences. To use them you must:
1. **Install and license them yourself**, together with their dependencies (MATLAB runtime, Origin, Blender, etc.);
2. **Provide a callable interface to DSH** (CLI / Python script / MCP / DSH plugin bridge) so DSH can invoke the software and retrieve output paths;
3. Without the software or an interface, the default path is Python only (`matplotlib` / `Pillow` / `scripts/paper_figure.py`, or `origin_style.py` which emulates Origin styling with matplotlib — it is not Origin itself).

- Companion figure skills: `whale-girl-academic-figures`, `chart-type-chooser`, `nature-figure-production`, `whale-girl-block-diagram`, `standard-flowchart`, `flowchart-draw`, plus `office*` for document layout. `paper_figure.py` itself needs only Python + numpy/matplotlib/Pillow, no DSH plugin.

### Supported figure styles (`paper_figure.py`)
- Types: `line`, `bar`, `scatter`, `box`
- Venue presets: `zh-journal`, `ieee-tran`, `ieee-access` (`ieee` aliases `ieee-tran`; `none`; `nature` is reference-only)
- Layout `single|double`; formats `pdf,png,eps,svg,tif,tiff`; DPI 300 (600 for IEEE line art possible)
- Fonts/languages (`--lang`, `--font`, `--font-size`), axes/ticks/grid/spines/log scales, automatic error bars (`_sd/_sem/_ci95/_err/_errlo/_errhi`), legends, markers, provenance/licence/AI-disclosure flags.
- Origin-style plots are optional (only when required by a venue/user) via `origin_style.py`.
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

### License
Apache-2.0. See `LICENSE`. Copyright 2026 dania-love.
