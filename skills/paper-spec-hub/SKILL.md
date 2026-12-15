---
name: paper-spec-hub
description: >-
  学术-论文规范总纲（母树干）：从选题检索到投稿自查的全流程规范与路由。要写论文、改论文、
  补文献、核引用、调图、排格式、查投稿要求时先读这一本，再按它指的子树干去用对应的 skill。
  触发词：写论文、论文规范、投稿、参考文献、找文献、文献综述、期刊格式、Nature、SCI、审稿、
  数据真实性、图表规范、cover letter、response to reviewers。
license: 本机自建（汇总自 Nature 系期刊 artwork guideline 与 GB/T 7714-2015）
---

# 学术-论文规范（母树干）

> 这是一棵树的**根**：它不自己画图、不自己查文献，它规定"什么时候该用哪本子 skill、按什么顺序、验收看什么"。
> 子树干清单见第五节；顺序不许颠倒。

## 一、四条硬规矩（优先于本文件其余内容）

1. **数据必须真实可溯源**：每个数字要么实测、要么有出处；禁止为讨好看编数据、编论文标题、编结论（含不利结果照报）。
2. **文献必须能点开核到**：题名—作者—年份—出处/DOI 对得上才算引用成立；**禁止凭记忆写参考文献**。
3. **图必须按目标期刊规格出**：论文图**默认**走通用学术插件包的 `specs/figure_rules.json` + `scripts/paper_figure.py`（数据图按目标期刊版式预设出图，带 CSV + meta 可复现）；只有需要 Nature 系 / 概念插图时再用 `chart-type-chooser` → `nature-figure-production`。非论文场景要 Nature 风格图时，**提示词写成：`使用标准 nature 格式生成……`**。两套规则版式不一致时以目标期刊《作者指南》为准。
4. **研究必须有创新点与完整逻辑链**（2026-12-15 导师指导）：任何开题/研究论文都要写明**创新点**（**理论价值或应用价值**）。研究型论文先梳**研究背景与理论基础**（哪怕从零开始的超级创新也有基础理论支撑，不得架空而谈），按「**真问题（当前社会或学术真实存在）→ 现有研究的新问题/不足 → 本文解决了什么问题 → 方法是什么、怎么实现并解决 → 创新点**」写进文章；综述论文先**基础理论**，再有**研究数据的收集与证据支持**，最后**综述总结或提出创新点**。细则见 `knowledge/03-题目与写法逻辑.md`「研究逻辑总则」与 `specs/writing_rules.json`（`intro.innovation_*` / `intro.background_foundation_first` / `intro.research_question_chain*` / `intro.survey_foundation_data_summary`）。

## 二、全流程八段（母干）

| 段 | 做什么 | 用哪本子 skill | 验收判据 |
|---|---|---|---|
| ① 选题与问题定义 | 一句话研究问题 + 变量/指标口径 | 本文件 + `project-logic-rigor` | 口径写死（单位、时间窗、样本量） |
| ② 检索 | 找文献：arXiv 直连用 MCP，跨源用 CLI | **`arxiv`（MCP，19 个工具）** + **`paper-search`**（CLI） | 至少两源交集；候选文献列表有出处 |
| ③ 核验著录 | 每条引用回查 DOI | `whale-girl-academic-citation` + CSL 样式（第四节） | 100% 可点开核对 |
| ④ 精读 | 提炼方法/数据/指标/结论 | `whale-girl-paper-reading` | 能复述别人怎么做的、局限在哪 |
| ⑤ 数据与实验 | 控制变量、基线、可复现 | `project-logic-rigor`、`eng-baseline` 流程 | 只动一个变量；脚本与原始数据落盘 |
| ⑥ 成图 | 先选图型再出图（88/180 mm、落版字号、矢量） | **`chart-type-chooser` → `nature-figure-production`** | 看图验收 + 落版字号报告 |
| ⑦ 写作与排版 | 结构与格式（中英分轨） | `whale-girl-paper-format`、`whale-girl-eng-report`、`whale-girl-human-writing` | 图表公式编号连续；正文引用上标 |
| ⑧ 投稿自查 | 格式/图/引用/声明四件套 | 本文件 §六 + `pandoc` 转换复核 | 清单逐条打勾，缺一条不改稿 |

## 三、子母树结构（谁管谁）

```
paper-spec-hub（母｜规范与路由）
├── 检索层   paper-search（CLI，20+ 源）
├── 核验层   whale-girl-academic-citation（GB/T 7714）+ CSL 样式库
├── 精读层   whale-girl-paper-reading
├── 成图层   通用学术插件包 figure_rules + paper_figure.py（数据图默认）；chart-type-chooser → nature-figure-production（Nature 系 / 概念插图）
├── 排版层   whale-girl-paper-format（中文期刊/毕设）· whale-girl-eng-report（工程类报告）
├── 打磨层   whale-girl-human-writing（去 AI 味）· whale-girl-office-beautify（只改格式不改字）
└── 工具层   pandoc（格式互转）· paper-search（下载/取全文）· csl（引用样式）
```

## 四、本机工具链（绝对路径，实测可用）

| 工具 | 路径 / 命令 | 说明 |
| --- | --- | --- |
| 文献检索 CLI | `D:\dsh-local\venvs\paper\Scripts\paper-search.exe` | `search "<query>" -n N -s openalex,arxiv`；**`-s fastest/fast` 在这版不吃，要写显式源名** |
| arXiv MCP | `mcp__arxiv__*`（19 个工具，**2026-11-30 已配好并实测**） | 缓存目录已指到 `D:\dsh-local\data\papers` |
| 格式转换 | `D:\tools\pandoc\pandoc-3.14\pandoc.exe` | docx↔md↔tex↔pdf（pdf 需 LaTeX 引擎） |
| 引用样式 | `D:\dsh-local\data\csl\`（nature / ieee / apa / gb-t-7714-2015-numeric） | 自 Zotero 官方样式库，CC BY-SA 3.0 |
| 绘图 Python | 两条：`D:\anaconda3\python.exe`（3.14，全）或 `C 运行时 + PYTHONPATH=D:\dsh-local\tools\pydeps`（3.12，matplotlib 3.11.2 + **scipy 1.18.1 + seaborn 0.13.2**） | 两条都能做统计；DSH 自带解释器直接跑不带 matplotlib |
| 地图 | pydeps 的 cartopy 0.26 + geopandas 1.2 | 脚本里必须 `cartopy.config['data_dir'] = r'D:\dsh-local\data\cartopy'`，否则自然地球数据会下到 `C:\Users\YOUR_NAME\.local\share\cartopy` |
| 弦图 | `conda run -p D:\dsh-local\envs\r Rscript 图.R` | R 4.5.3 + circlize 0.4.18（conda-forge 独立环境，不写注册表）；直接调 `envs\r\Scripts\Rscript.exe` 会缺 DLL |
| PDF 读改/压缩 | pydeps 的 pikepdf 10.18 | `compress_streams=True` 实测可压；不依赖 Ghostscript |
| PDF 渲染 | `conda run -p D:\dsh-local\envs\graphics gswin64c` | Ghostscript 10.08，PDF→PNG 实测通过 |
| 矢量转换/拼版 | `conda run -p D:\dsh-local\envs\graphics inkscape` | Inkscape **0.91（旧版）**，CLI 是 `--export-png`；1.x 新语法不可用，交互拼版建议手动装 1.4 便携版 |
| 交叉引用 | `D:\tools\pandoc\pandoc-3.12.1\pandoc.exe --filter ...\pandoc-crossref.exe` | crossref 0.3.26 按 pandoc 3.12.1 编译，**必须成对用**；3.14 下会警告且输出不正确（已从 3.14 目录移走） |
| 改稿 diff | `D:\texlive\2026\bin\windows\latexdiff.exe` | LATEXDIFF 1.4.0 |
| 文献库 | `D:\dsh-local\data\refs.bib` | 1 条已核条目（arXiv 2206.02262）；新条目必须带 DOI/arXiv 且回查 |

检索示例（实测通过，返回 4 篇）：

```bat
"D:\dsh-local\venvs\paper\Scripts\paper-search.exe" search "nature figure design" -n 2 -s openalex,arxiv
```

### arXiv MCP 工具（19 个，链路已通）

| 想干什么 | 用哪个工具 |
| --- | --- |
| 按题目/作者/分类搜 | `search_papers`（支持 `ti:` `au:` `abs:` `cat:`、AND/OR/ANDNOT、日期区间） |
| 看摘要再决定要不要读 | `get_abstract` |
| 下载全文并读 | `download_paper` → `read_paper` / `get_paper_outline` / `read_paper_section` |
| 要原始 LaTeX（改公式/复用图） | `get_paper_latex` / `list_paper_latex_sections` / `get_paper_latex_section` |
| 要 BibTeX 引用 | `export_citations`（用 arXiv 官方元数据，不是模型生成） |
| 查这篇被谁引/引了谁 | `citation_graph`（走 Semantic Scholar，无 key 会限流） |
| 跟踪某个方向新论文 | `watch_topic` → `check_alerts` |
| 看本地已下载清单 / 全文检索 | `list_papers` / `search_paper_text`（走本地 cache，不联网） |
| 管理追踪（列出/删掉） | `list_watches` / `unwatch_topic` |
| 重建本地索引 / 语义相似 | `reindex` / `semantic_search`（只对自己下载过的库生效） |

**两个实测坑**：
- **首次调用会慢**（DNS/TLS 冷启动，实测 10 秒；之后 <1 秒），偶尔撞 50 秒超时 → **重试一次就成**。
- `citation_graph` 走 Semantic Scholar，无 key 时容易 `rate_limited`；OpenAlex / S2 也会返回 **HTTP 429**（免费额度按 IP 共享），遇限流就用 `paper-search -s crossref,arxiv` 绕开。

## 五、投稿前自查（八段收口）

- [ ] 研究问题一句话说清；口径（单位/时间窗/样本量）写死
- [ ] 每条引用都能点开核到题名—作者—年份—DOI
- [ ] 数据图：图型有理由（不是"好看才画"）、落版字号合规、导出 PDF/SVG
- [ ] 图能单独看懂：坐标轴有量纲、色标有单位、n 标明、误差是 CI 还是 SD 写明
- [ ] 表格/公式编号连续，正文引用与实际图表号一致
- [ ] 中英文格式分轨（中文：题名—摘要—关键词—中图分类号；英文：IMRAD）
- [ ] 声明齐：数据可得性、利益冲突、作者贡献、基金
- [ ] 不出现"约/大概/应该"当结论；未测的不写，不确定的标明

## 五之二、中文论文硬规则（2026-12-07）

这十条优先于“文风偏好”，每次写/改中文论文都按此执行：

1. **编号/字母必须有序**：1/2/3、A/B/C、a/b/c 等连续标记必须按顺序出现。若实验执行顺序确实不是字母序，首次出现先给“编号—含义—顺序”表；正文后续不再混用。实验组 A/B/C 与会话角色 E/F 要分开，防止同名冲撞。
2. **引用一律上标**：正文引用写成 Word 上标角标（如 `[1]`、`[1-3]`），与文后条目一一对应；不得把 `[1]` 写成普通正文方括号。
3. **人称**：不写“主人”“用户”；指被服务的人写“我/我们”。指模型自身写“模型/大语言模型/Agent”，按任务选一个，不混用。
4. **不用白话比较句**：不写“本文不与其做优劣比较”。写“本文重在阐述一套新的可行性工程方法，并对方法设计、落实与验收进行说明。”“新”点到为止，不展开“新在哪”。
5. **工程规模要落地**：必须写清做了什么、涉及哪些模块、代码/账本/实验/索引的规模与可核数字；让审稿人看得出这是真实工程，不是演示脚本。
6. **参考文献必须可查且一字不差**：标题、作者、年份、刊名/会议、卷期、页码、DOI/URL 必须能点开核到；核不全的条目不进正文、不进文后，不用“?”或“待补”充数。
7. **英文缩写首现格式**：`英文全称（缩写，中文注释）`，例如 `Engineering Context Matrix (ECM，工程上下文矩阵)`；后文才可单用缩写。
8. **少叠防御句**：局限集中写在实验节/结论一次；不要每节都“不主张/不比较/不能证明”。能正面陈述设计与验收，就不靠免责声明撑严谨。
9. **正文不用项目符号清单**：定义、步骤、指标用“（1）（2）……”随句展开或分段；`•` 只在附录、协议、检查表里用，核心期刊正文不堆 bullet。
10. **代码/注释片段单独成块**：用等宽字体（Consolas 9 pt）、首行缩进 0、行距 1.0、浅灰底、前后 6 pt；不继承正文首行缩进，不逐行不同间距；需要语法高亮时可截图，但源文本必须可核。



## 六、跟其他流程怎么接

- 任务像"写论文/查文献/投稿" → 走 `research` 或 `doc-write` 流水（两条已内置本文件的段序）
- 任务要"出图" → 第⑥段，先 `chart-type-chooser` 后 `nature-figure-production`
- 任务只是"改个格式/美化" → `whale-girl-office-beautify`（内容指纹守卫，一个字不改）

## 七、来源与许可

- 图规范、配色、面板配方：`chart-type-chooser` / `nature-figure-production`，源自 https://github.com/Alto-R/nature-figure-craft （代码 MIT / 文档 CC BY 4.0）
- 检索：`paper-search`，源自 https://github.com/openags/paper-search-mcp
- 引用样式：https://github.com/citation-style-language/styles （CC BY-SA 3.0）
- 格式转换：https://github.com/jgm/pandoc
- 本文件为**本机汇总**，不是任何期刊的官方规范；具体投稿以目标期刊 artwork guideline 为准。
