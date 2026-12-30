---
name: paper-writing-toolkit
description: >-
  通用论文写作与学术成图知识包（跨 Agent 可用）：选题与题名、摘要与段落写法、期刊排布格式
  （zh-journal / ieee-tran / ieee-access 三套预设）、图题与 13 类插图规范、Origin 2026 与
  MATLAB R2025b / Origin 2026 学术绘图通法（knowledge/08、10、11 + skills/origin-matlab-figure-craft）、
  论文数据图脚本 paper_figure.py（回落路线）、LaTeX 模板与提示词包。
  科研/学术成图：运行环境已接入 MATLAB/Origin 时默认优先它们，否则回落 paper_figure.py。当任务涉及写论文、改论文、排版、配图、投稿格式自查时加载。
---

# paper-writing-toolkit

这是本目录的入口技能。加载后请按以下顺序使用：

1. 先读 `AGENT_BOOTSTRAP.md`（给任意 Agent 的引导与工作流）。
2. 按任务读 `knowledge/`：
   - `01-软件与格式总览.md` 工具链分工
   - `02-论文排布格式.md` 版面实测 + 期刊差异
   - `03-题目与写法逻辑.md` 题目/摘要/段落写法
   - `04-生图与插图.md` 插图样式与位置
   - `05-外部检索与CSDN.md` 检索来源汇总
   - `06-审计记录.md` 审计发现与来源可信度
   - `07-生图技术与工具链.md` 工具链调研（历史，默认引擎已改为 MATLAB/Origin）
   - `08-Origin-MATLAB-学术绘图通法与原理.md` 为什么这样采数据/定坐标/选色/选图型 + 少提示词模板 + 自动矢重绘工具附节
   - `09-熟练度实验记录-Origin-MATLAB.md` 995 篇全量识别 + 7 张手工精仿 + 168 张自动重绘（v10）
   - `10-Origin-MATLAB进阶成图-外部检索与实测.md` CSDN/官方文档经验 + 实测记录（断轴充分条件、y2.type 陷阱、print/exportgraphics 差异、EPS/PDF 矢量）
   - `11-MATLAB与Origin学术制图权威规范学习.md`（2026-12-24 广查：默认参数、出版规范与落地规则）
3. 机器可读参数：`specs/format_presets.json`、`specs/writing_rules.json`、`specs/figure_rules.json`。
4. 模板：`templates/prompt-pack.md`、`paper-ieee.tex`、`paper-zh.md`、`figure-caption-guide.md`。
5. 脚本：`scripts/paper_figure.py`（用法 `python paper_figure.py --help`；可选用 `PAPER_FIGURE_PYDEPS` 指向额外的包目录）。
   - **科研/学术成图路线**：运行环境已安装并接入 MATLAB/Origin 时，无特殊命令默认优先 **MATLAB**（`MATLAB使用/paper_figure_matlab.py`：line/line_symbol/scatter/bar/area/stem/box/hist/heatmap + `--spec` 多面板；`--style acad|default|origin`、`--venue`/`--layout`；MATLAB 可执行文件由 `MATLAB_EXE` 或 `--matlab` 指定，默认 PATH 里的 matlab）或 **Origin**（`origin使用/paper_figure_origin.py`：Origin COM，需带 pywin32 的 Python，`WIN32_PY` 可指定；line/scatter/line_symbol/bar/area/box + 对数轴/轴范围/线宽/网格/图例多行）。用户明确点名 matplotlib/Python、或两引擎不可用/未接入时，回落 `scripts/paper_figure.py` 并在交付里说明原因。原理与选型见 `knowledge/08-Origin-MATLAB-学术绘图通法与原理.md`、`skills/origin-matlab-figure-craft/SKILL.md` 与 `skills/whale-girl-academic-figures/SKILL.md`。
6. 语料索引：旧本地 PDF 清单仅作历史归档，当前运行入口不依赖它；本仓库不分发作者本地的语料、实验数据与样例资源。

7. **学术 skills 分支**：`skills/` 下合计 **25 本**（旧 academic/paper 24 本 + `skills/origin-matlab-figure-craft/`，用少量提示词调度 MATLAB/Origin 画精确复杂学术图；配合 `knowledge/08`、`knowledge/11`），索引见 `skills/README.md`；按任务关键词匹配后读对应 `skills/<名字>/SKILL.md` 全文。

8. **研究逻辑总则（2026-12-15 导师指导，写作前必读）**：任何开题/研究论文必须写明**创新点**（**理论价值或应用价值**）；研究型论文先梳理**研究背景与理论基础**（不得架空而谈），按「**真问题 → 现有研究的新问题/不足 → 本文解决什么问题 → 方法是什么、怎么实现并解决 → 创新点**」的逻辑写进文章；综述论文同样「**基础理论 → 研究数据收集与证据支持 → 综述总结/创新点**」。细则见 `knowledge/03-题目与写法逻辑.md` 开头「研究逻辑总则」与 `specs/writing_rules.json` 的 `intro.*` 规则。

硬约束：不编造数字与引用；每条规则的依据标签（实测 / 规范 / 经验）要保留；PDF 是版面真值、
Word 只作文字结构语料；中文期刊不等于单栏。
