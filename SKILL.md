---
name: paper-writing-toolkit
description: >-
  通用论文写作与生图知识包（跨 Agent 可用）：选题与题名、摘要与段落写法、期刊排布格式
  （zh-journal / ieee-tran / ieee-access 三套预设）、图题与 13 类插图规范、可执行的
  论文数据图脚本（paper_figure.py，输出 PDF+PNG+CSV+meta）、LaTeX 模板与提示词包。
  当任务涉及写论文、改论文、排版、配图、投稿格式自查时加载。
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
3. 机器可读参数：`specs/format_presets.json`、`specs/writing_rules.json`、`specs/figure_rules.json`。
4. 模板：`templates/prompt-pack.md`、`paper-ieee.tex`、`paper-zh.md`、`figure-caption-guide.md`。
5. 脚本：`scripts/paper_figure.py`（用法 `python paper_figure.py --help`；脚本会自动把 `D:\dsh-local\tools\pydeps` 加进 sys.path（存在时），如不在默认路径用 `PAPER_FIGURE_PYDEPS` 指定）。
6. 语料索引：`datasets/corpus_index.jsonl`（本地 PDF 清单）、`datasets/G_csdn.jsonl`（CSDN 线索）。

7. **学术 skills 分支**：`skills/` 下有 24 本学术 skill（academic 域 22 本 + paper 域母树干 2 本），索引见 `skills/README.md`；按任务关键词匹配后读对应 `skills/<名字>/SKILL.md` 全文。

8. **研究逻辑总则（2026-12-15 导师指导，写作前必读）**：任何开题/研究论文必须写明**创新点**（**理论价值或应用价值**）；研究型论文先梳理**研究背景与理论基础**（不得架空而谈），按「**真问题 → 现有研究的新问题/不足 → 本文解决什么问题 → 方法是什么、怎么实现并解决 → 创新点**」的逻辑写进文章；综述论文同样「**基础理论 → 研究数据收集与证据支持 → 综述总结/创新点**」。细则见 `knowledge/03-题目与写法逻辑.md` 开头「研究逻辑总则」与 `specs/writing_rules.json` 的 `intro.*` 规则。

硬约束：不编造数字与引用；每条规则的依据标签（实测 / 规范 / 经验）要保留；PDF 是版面真值、
Word 只作文字结构语料；中文期刊不等于单栏。
