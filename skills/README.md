# 学术 skills 分支索引

> 从「技能调度-学术」合并进来的学术 skill：旧 academic/paper 共 24 本 + 2026-12-24 新增 `origin-matlab-figure-craft`，本包 `skills/` 合计 **25 本**。原生 `office*` 仍由 DSH 提供，包内保留副本。运行时统一由 D:\dsh-local\skills 与 skill-domains.json 调度。
> 每条来自该 skill `SKILL.md` 的 frontmatter（name / description），非人工改写。

## 怎么用

- 按任务关键词匹配下面的简介，再读 `skills/<目录>/SKILL.md` 全文。
- 各 skill 的脚本/参考资料都在自己目录里（如 `standard-flowchart/mermaid-rules.md`、`whale-girl-block-diagram/scripts/`、`nature-figure-production/assets/`）。
- 4 个 `office*` 来自 DSH 插件自带（`@deepseek-ai/dsh-skill-office`），这里保存的是它们的 SKILL.md 副本。

## 目录（25 本）

### chart-type-chooser  `chart-type-chooser`

Decide WHICH chart to draw before drawing it. Profiles the data file first, proposes the candidate claims that data can actually support (numbers already computed), lets the user pick one and choose among the expensive options (map or no map, facets or one panel, points or summary), then returns two or three candidate chart types with reasons, the rejected alternatives, the encoding plan, and an anti-pattern check. Covers roughly seventy chart types across nine communicative intents: comparison, distribution, composition, relationship, trend, spatial, flow and network, uncertainty and inference, and conceptual schematics. Use when the user asks "which chart should I use", "how should I visualise this", "is a pie chart okay here", "my figure does not communicate", when planning a paper's figure set, or before writing any plotting code. 【中文】科研配图第一步：先决定该画哪种图，再写绘图代码（数据画像 + 候选图型 + 被否方案 + 编码方案）。

### flowchart-draw  `flowchart-draw`

流程图绘制库（E 盘工程库）：把一件事拆成有逻辑的步骤再画出来——先推导再落笔，判定点、分支、异常、回环各就各位，符号按 GB/T 1526 规范，出正交连线的 PNG。工程项目流程、软件流程、硬件流程都走这里；画之前先用本库的三步推导法，再交给 engdiagram.py 渲染。

### nature-figure-production  `nature-figure-production`

Produce, style and audit submission-ready research figures once the chart type is settled. Use for Nature-family artwork, matplotlib styling, distributions, forest plots, compositions, fits, densities, timelines, matrices, Sankey flows, small multiples, maps, quadrant plots, chord diagrams and multi-panel assembly, or when a figure looks unprofessional or bare. Applies landed type sizes, 88/180 mm widths, semantic palettes, editable PDF/SVG plus PNG previews, standalone legends and a submission checklist. For chart-type selection use chart-type-chooser first. Excludes slides, posters, dashboards and conceptual schematics without data. 【中文】科研配图第二步：按 Nature 系期刊终稿规格出图（88/180 mm 栏宽、落版字号、可编辑矢量、语义配色、多面板拼版、投稿审查）。

### office  `office`

Create or edit Office files; inspect Office files and PDFs. Load before rendering, conversion, or recalculation to enable office_render, office_convert, and office_recalculate next step.

### office-docx  `office-docx`

Create, read, edit, and validate Word documents (.docx).

### office-pptx  `office-pptx`

Create, read, edit, and validate PowerPoint presentations (.pptx).

### office-xlsx  `office-xlsx`

Read, create, edit, and validate Excel workbooks, data, and formulas (.xlsx).

### paper-search  `paper-search`

文献检索与下载（本机 CLI，20+ 数据源）：要在 arXiv / OpenAlex / Crossref / PubMed / Semantic Scholar / Unpaywall 等源里找论文、按 DOI 查、下载 PDF、抽取全文时用它。 触发词：找文献、搜论文、查文献、下载论文、取全文、DOI、arXiv、知网替代、文献检索。

### paper-spec-hub  `paper-spec-hub`

学术-论文规范总纲（母树干）：从选题检索到投稿自查的全流程规范与路由。要写论文、改论文、 补文献、核引用、调图、排格式、查投稿要求时先读这一本，再按它指的子树干去用对应的 skill。 触发词：写论文、论文规范、投稿、参考文献、找文献、文献综述、期刊格式、Nature、SCI、审稿、 数据真实性、图表规范、cover letter、response to reviewers。

### standard-flowchart  `standard-flowchart`

标准流程图绘制规则库（mermaid 语法 + 黑白主题 + 符号对照 + 框内标点约束 + Word 插入）：要画论文或报告里的流程图、把草图改成规范流程图、mermaid 渲染炸了、图插进 Word 后发虚或压字时用它。触发词：流程图、流程图绘制、mermaid、flowchart、总流程图、判定框、开始结束框、黑白主题、themeVariables、图宽、上下型环绕、框内标点、符号规范。

### whale-girl-academic-citation  `whale-girl-academic-citation`

学术文献的检索、核验与著录规范（GB/T 7714-2015）。当主人说「找文献、加引用、参考文献、查论文、引用要真实」时用它：规定检索源与核验顺序（arXiv API / Crossref / IEEE Xplore / Science / CNKI / 万方），要求每条文献必须能点开核到题名—作者—年份—出处—页码/DOI，禁止凭记忆写引用；给出期刊、会议、专著、学位论文、标准、电子资源的著录模板与常见错误清单。

### whale-girl-academic-figures  `whale-girl-academic-figures`

学术论文/科研数据图：运行环境已接入 MATLAB/Origin 时默认优先它们（MATLAB 首选）（`MATLAB使用/paper_figure_matlab.py`），要 Origin 版式/模板/工程文件时用 Origin 2026 COM（`origin使用/paper_figure_origin.py`）；只有用户明确点名 matplotlib/Python，或两引擎都不可用时才回落 `scripts/paper_figure.py` 并写明原因。按数据类型选图型（趋势/比较/分布/构成/关系），强制坐标轴量纲、误差棒、样本量、色盲友好配色与 300 dpi 输出，要求原始数据落盘且图可由脚本复现。

### origin-matlab-figure-craft  `origin-matlab-figure-craft`

科研/学术成图的引擎路由与精修工艺：环境已接入时 MATLAB 首选，Origin COM 用于其版式/模板/工程；matplotlib 回落。覆盖数据→图→度量→交付、像素校准、防骗分与两引擎实测坑；配套 `knowledge/08`、`MATLAB使用/`、`origin使用/`。

### whale-girl-block-diagram  `whale-girl-block-diagram`

画工程图：流程图（工程/业务）、软件分层与模块框图、硬件系统框图，都按规范出 PNG。几何由脚本保证——正交连线、无斜线、符号标准、字号统一。主人说「画个流程图 / 画个框图 / 系统结构图 / 数据流图 / 整改这张图」时用它。

### whale-girl-blurry-ocr  `whale-girl-blurry-ocr`

模糊文字识别强化：针对分辨率不足、低对比、运动模糊、倾斜、噪点、手写的图片，用预处理（放大/灰度/增强/二值化/去噪/锐化）+ 三轮识别互证 + 形近字与学科上下文校正，把字认准；不确定的关键字必须标注，绝不编造看不清的内容。

### whale-girl-eng-report  `whale-girl-eng-report`

大学生工程类报告的统一骨架与验收标准：实验报告 / 课程设计 / 毕业设计 / 技术方案四类模板，图表公式编号、有效数字、数据真实性红线、交稿前自查清单；写报告、做课设、交实验、写方案时用它。

### whale-girl-human-writing  `whale-girl-human-writing`

人味儿写作：她写长一点的东西（总结、感想、给主人的小作文、知识卡片）时用——去掉 AI 味的骨架词与客服腔，写具体的事、留口语节奏。

### whale-girl-manuscript-ocr  `whale-girl-manuscript-ocr`

手写手稿/信纸稿/设计稿照片的识别与结构化还原：按原生分辨率把照片切成 3~4 条带逐条读（整张缩放会把小字读糊），表格还原成「左项 / 右项」两列，划掉的句子标「划改」，箭头和括号里的批注单独标出来，最后给「一句话结论 + 逐句原文」两版，看不清的字标〔?〕绝不编造。触发：手稿、手写、这页写的是什么、识别手稿、笔记本照片、设计草稿。

### whale-girl-math-logic  `whale-girl-math-logic`

字符与数学逻辑识别：先把数学符号/公式认准（分数、根号、积分上下限、矩阵、希腊字母），再按数学逻辑推导；覆盖高中（函数/数列/三角/立几/解几/概率/导数）、高等数学（极限/微分/积分/级数/微分方程）、线性代数与概率统计；给答案+关键依据，认不准的符号先确认，绝不编造推导。

### whale-girl-office-beautify  `whale-girl-office-beautify`

美化已有的 Word（.docx）/PPT（.pptx）：只改字体、字号、行距、段距、缩进、标题层级、表格样式、图片尺寸与版心，**一个字都不改**。内置内容指纹守卫（改动了就自动回滚）。主人说「美化一下这份 PPT / 把这份 Word 排版弄好看点 / 统一一下格式 / 按论文格式排一下」时用它。

### whale-girl-paper-format  `whale-girl-paper-format`

中文学术论文排版与结构规范（期刊/课程论文/毕设通用；实现层 docx_kit 自动处理中文字体/行距/页边距/图表题注/页码；正文引用一律上标角标；英文论文一律 IMRAD 结构）。当主人说「写论文、写期刊、按标准格式、投稿、课程论文」时用它：给出题名—作者—单位—摘要—关键词—中图分类号—英文摘要—正文分级标题—图表公式编号—参考文献的标准骨架与字号行距细则，并附一份发稿前自检清单。版式依据 GB/T 7713.2 与中文核心期刊通例（本机已无样张目录，按规范执行）。

### whale-girl-paper-reading  `whale-girl-paper-reading`

论文精读：读论文/PDF/教材：先一句话结论（≤40字）→ 三要点（问题动机/方法/实验）→ 局限与可疑处 → 对主人的用处；术语先中文再英文、公式说清符号与直觉；不编造没读到的内容，题目走题库 skill。

### whale-girl-quiz-bank  `whale-girl-quiz-bank`

题库拓展：把做过的题、错题、高频考点沉淀进她自己的记忆库，下次同类题直接会；主人说「这题错了/答案是 X」时立刻记下来，越做越准。

### whale-girl-quiz-scan  `whale-girl-quiz-scan`

题目识别与扫描做题：主人发来试卷/作业照片时，只把完整题目挑出来作答——说明文字、导航、解析、SEO 段落一律挡掉；判断题、填空题、多选题，以及选项是「正确/错误」这类单选按钮的题，都要认出来。

### whale-girl-visual-answer  `whale-girl-visual-answer`

复杂题与画图回答：几何/受力/电路/框图/流程图/函数图像/表格这类光靠文字讲不清的，识别后必须配图——用 Pillow 出 PNG 存进数据目录 qq-out，回答里单独一行写 [图] 文件名.png，QQ 桥会把它发出去；不只靠文字硬讲、不画错数值、画不出来要说明白。


## 2026-12-23 新增

| skill | 说明 |
| --- | --- |
| `origin-matlab-figure-craft` | 用少量提示词调度 Origin 2026 / MATLAB R2025b（环境需已安装并接入） 画精确、复杂、严谨的学术数据图；配套 `knowledge/08-Origin-MATLAB-学术绘图通法与原理.md` 与 `MATLAB使用/`、`origin使用/` 两个引擎目录。 |
