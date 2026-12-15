# 外部检索与 CSDN 知识汇总（G · 定稿）

> 定稿/更新：2026-12-14 20:05 (Asia/Shanghai)（第一轮 19:30 + 第二轮补充：§7.2b GB/T 6447—2025 正式版全文、§9.8 CSDN 补充批、§10 二轮实测）；供 `通用学术插件包\knowledge\05-外部检索与CSDN.md` 使用（请 lead 重新复制）。
> 范围：论文排布格式（D 方向）、题目逻辑（E 方向）、生图/插图（F 方向）、AI 图像出版政策、图表/报告/许可规范、本机环境与来源可用性。
> 取值说明：**全文已抓**＝我下载 PDF/读网页正文并提取核对；**搜索摘要级**＝抓取被 CSDN 安全验证（HTTP 521）/页面 403/超时挡住，只引用了搜索结果片段，未读到全文；**实测**＝本机运行/测量；**无原文**＝检索后未找到权威规定。下游引用必须保留这个级别。

## 定稿速查（10 条最常用结论；每条只写要点，来源与原文见对应小节）
1. **期刊作者指南最高优先**；任何通用规范（国标/CSDN/本汇总）与目标刊冲突时从刊。（§1.1）
2. **中文题名**：GB/T 7713.2—2022 4.2.1「一般不宜超过 25 字」；副题名允许但**国标不规定用「——」还是「：」**（各刊不同）。（§7.1、§1）
3. **中文摘要**：GB/T 7713.2 4.2.3——报道性约 400 字、报道/指示性约 300 字、指示性约 150 字；报道性摘要**可采用**结构式；摘要应符合 **GB/T 6447—2025《文献摘要编写规则》**（2026-02-01 实施，替代 1986 版：一次文献作者自撰摘要**可用第一/第三人称**（我们/笔者/本文均可），第三方二次文献摘要须第三人称；篇幅「宜」400/300/150 字左右；旧 1986 版「第三人称」要求已废）。（§7.1、§7.2、§7.2b）
4. **关键词**：3～8 个为宜（GB/T 7713.2 4.2.4、CY/T 173 4.3）；应写英文关键词；按重要性排序、分号分隔（CY/T 173）；「避免与题名重复」非国标原文。（§7.1、§7.3）
5. **IEEE**：题名 Title Case 规则（实词+从属连词大写；冠词/并列连词/短介词小写；>3 字母介词大写）；摘要 **150–250 词、单段**；Index Terms **字母序**、摘要部分末段；题名不用缩写除非不可避免；缩写首次在 Abstract 与正文各自定义。（§7.6–7.8）
6. **图件**：Nature 5–7pt/8pt 面板标签、89/183mm、主图矢量、照片≥300dpi；IEEE 最终印刷 8pt、线图 600dpi/照片 300dpi；Elsevier 正文 7pt/上下标≥6pt、halftone 300/组合 500/线图 1000dpi；中文常见图内字≥6号（约 7.5pt，期刊实例）、CY/T 171 为推荐性行业标准。（§3、§8.6）
7. **图题/表题**：图题在图下（GB/T 7713.2 5.4.3、CY/T 171 7.2.1.1）；表题在表上方且居中（5.5.3、CY/T 170）；IEEE 图题 `Fig. 1.` + 句点 + em space + 题文；表题 `TABLE I` 罗马数字；中文图题按刊可双语。（§7.6、§8.6）
8. **生成式 AI 图像**：Elsevier（2026-08-18）允许 AI 辅助解释性示意图并须图注披露，数据/原始研究图严格、通用 AI 不做 graphical abstract；Springer Nature「generally no」；Nature Geoscience 不允许；**数据图只用代码脚本从原始数据生成，不用扩散模型**。（§5）
9. **复用**：非 CC/OA 需 permission + 图注「Reprinted/Adapted with permission from [ref]」；CC BY 需署名+许可+是否改动；**只用 [n] 不能代替许可**。（§8.6）
10. **本机实测**：TeX Live 2026 在 `D:\texlive\2026\bin\windows` 可运行；matplotlib 3.11.2/Pillow 13.0.0（`D:\dsh-local\tools\pydeps`）；pylibs 有 pdfplumber 0.11.11、PyMuPDF、pdf2docx 等；Word 版为 PDF→Word 转换件，**版面以 PDF 为真值**。（§8.2、§8.5、§6.1）

---

## 0. 检索可得性（实测）
- CSDN 普通 `web_fetch` 与 `mcp__web-search-safe__web_fetch` 多次返回 HTTP 521（页面正文是「请进行安全验证」），例：`qq_35082030/147580040`（图表设计规范）、`m0_56382522/143403188`（论文写作总结）、`Allenkx/130347373`（Title）、`ask/9299970`（Origin 画布）、`weixin_65725423/148178126`（三线表）。这两篇抓到了正文：`chenby186119/150460646`、`qq_35082030/147577707`。
- 结论：**CSDN 只当「线索与教学经验」用；数字/硬规范要落到期刊官方文档或国标/标准原文。**

---

## 1. 论文排布格式（D 方向）

### 1.1 期刊论文的格式和排版要求（CSDN，全文已抓）
来源：https://blog.csdn.net/chenby186119/article/details/150460646

- **核心原则**（原文）：①一致性（字体/字号/缩进/行距/标题层级/图表编号/引用格式全文统一）②清晰性 ③**遵循指南：目标期刊的《作者指南》是最高准则，任何通用规范都必须服从期刊的具体要求** ④简洁专业。
- **标题**：简洁准确、含关键词便于检索；通常不超过 20 个单词；避免缩写（通用缩写首次出现仍需全称）；通常为名词性短语；排版通常 14–18pt 加粗、单倍或 1.5 倍行距。
- **作者信息**：所有作者全名、单位（部门/城市/国家）、明确通讯作者并给邮箱、贡献声明与利益冲突（看期刊要求）。
- **摘要**：能独立于正文；通常含研究背景/目的、方法、主要结果（关键数据）、结论/意义；只陈述事实不评价、不引文献、不出现图表；通常 150–250 字；单一段落（除非结构式摘要）。关键词紧随其后 3–8 个，分号或逗号分隔，避免与标题过度重复。
- **正文排版**：西文常用 Times New Roman / Arial / Helvetica；中文常用宋体（标题黑体）；字号通常 10pt、11pt 或 12pt；行距单倍或 1.5 倍；页边距通常不小于 2.5cm；正文段落通常两端对齐；段落缩进全文统一；页码底部居中或右下角。
- **标题层级**：同级标题的字体/字号/加粗/斜体/编号/对齐/前后间距必须完全一致；Level 1 示例 14pt Bold 左对齐编号、Level 2 12pt Bold 编号、Level 3 11pt Bold Italic 编号、Level 4 11pt Italic run-in。文中注明「**仅供参考，必须按期刊要求调整**」。避免标题孤立在页面末行。
- **正文内容**（原文归纳）：
  - Introduction：背景、问题、目的、意义、前人工作与研究空白、研究目标与假设。
  - Methods：研究设计、对象（样本）、材料、仪器、步骤、数据分析方法，确保可重复性。
  - Results：客观呈现主要发现，用文字/表格/图形；**不解释结果**，按逻辑顺序、与方法的顺序对应。
  - Discussion：解释结果含义，与引言问题及前人研究对比，分析是否支持假设，探讨意外发现、局限性、意义、未来方向。
  - Conclusion：单独段落或小节，简明总结最核心发现与贡献，呼应引言中的目的；避免简单重复结果；不引入新信息。
- **图表（通用）**：自明性（标题+图例/表注不看正文也能理解）；必要性；正文必须在相关位置明确引用（如 `(see Figure 1)`、`As shown in Table 2`）；**图与表分开独立编号**（Figure 1/2…、Table 1/2…）按出现顺序贯穿全文；嵌入正文时放在首次引用之后尽量靠近，或按期刊集中放在正文之后、参考文献之前；**图片通常要求 300 dpi 或更高**、线条清晰、避免截图。
- **图**：标题位于图**下方**，以「**Figure [编号]:**」开头（加粗）后跟描述性标题；图例在图内或紧邻图下方（标题上方），解释符号/线条/颜色/缩写；坐标轴清晰标注名称与单位；图内文字通常无衬线（如 Arial）**字号不小于 8pt（印刷后看清）**；矢量（.eps/.pdf）与位图（.tiff/.jpg）区分。
- **表**：标题位于表**上方**，以「**Table [编号]:**」开头（加粗）；**三线表**是主流（顶线、底线、表头下分隔线，避免竖线与多余横线）；表头含单位（如 `Concentration (mg/L)`）；数字通常右对齐或小数点对齐；缺失数据用标准符号（NA、ND）并说明；表注在表下方用上标小写字母；表内文字通常比正文小一号（9–10pt）。
- **参考文献**：正文引用与文末列表必须互相覆盖；作者/年份/标题/期刊/卷期/页码/DOI 必须准确；严格按期刊指定格式（APA/MLA/Chicago/Vancouver/IEEE/Harvard 差异在作者名写法、标题大小写、期刊名缩写、标点、斜体、DOI 位置）；顺序编码制按首次出现顺序编号；作者-年份制按第一作者姓氏字母序，同作者按年份；通常悬挂缩进、单倍行距。常见正文引用形式：作者-年份 `(Smith, 2020)`；顺序编码 `[1]` 或上标数字 `[1,3]`、`[1-3, 5]`。
- **投稿前**：原文强调务必先读目标期刊《作者指南》/《投稿须知》，以上多为通用示例。

**可落地成 D 的检查表（非原文新增，是归纳）**：字体统一、字号统一、行距统一、标题层级样式一致、图表独立编号且正文引用、图注在图下表注在表上、图内字≥8pt、三线表、参考文献正文一一对应且格式按目标期刊、首行缩进与对齐统一。

### 1.2 【ACL 系列论文写作指北 01-摘要怎么写】（CSDN，全文已抓）
来源：https://blog.csdn.net/qq_35082030/article/details/147577707

- 摘要四问框架：**What**（解决哪个具体问题，避免泛泛而谈）/ **Why**（为什么重要）/ **How**（方法与创新点、与他人工作的区别）/ **Results**（用数据和结论证明价值）。
- 四步闭环：背景引入（一句话精准描述任务）→ 问题陈述（具体技术挑战，不要「Previous works are not effective enough」这类空话，语气不过激）→ 方法概述（提出方法名，只讲核心机制，不堆砌技术细节）→ 结果与贡献（**量化成果**，明确超过哪些基线、提升哪些指标，比如「outperforms SOTA by X points」）。
- 常见误区：背景冗长（「With the rapid development of AI…」）、缺乏创新点（只应用现有方法）、结果空泛（「performs well」）、技术细节堆砌（如层数/结构细节留给正文）。
- 文章称审稿人常在 30 秒内决定是否深入看，摘要 150–200 字（这是该文经验说法，**不是规范**，引用时注明是经验）。

### 1.3 计算机专业研究生核心能力培养(5)——论文写作的结构与方法（CSDN，搜索摘要级）
来源：https://blog.csdn.net/qq_35082030/article/details/165244408

- **引言**要给读者足够理由：为什么有这个问题、为什么已有方法还不够、本文思路如何回应这些不足；区分「研究意义」与「本文动机」。
- **全篇信息一致性**（很重要，可直接给 E/D）：**如果标题强调效率、摘要主要讲准确率、引言最后又落到可解释性，读者就很难判断论文到底想解决什么。** 标题、摘要、引言是「信息逐步展开」的关系：标题让读者迅速定位，摘要形成整体认识，引言提供背景和理由。
- 摘要每句话应标出用途（说明任务 / 指出不足 / 表达核心思路 / 交代关键做法 / 报告主要发现）；「现有方法仍存在挑战」「我们提出了一种新颖有效的框架」「大量实验证明了优越性」——语言没错但信息量很少。
- 实验条件要写清楚；已有模块可概括但影响复现的条件不能省；数据集与标准方法引用来源。

### 1.4 参考文献格式工具（CSDN，搜索摘要级）
- Zotero 设置中文引用格式：https://blog.csdn.net/w_chuanqi/article/details/145102604 —— zotero 自带 GB/T 7714-2015 样式有缺陷，英文文献多作者时会出现「等」；原因是双语格式按文献「语言」字段判断输出格式。
- word 用 EndNote 21 插入国标参考文献：https://blog.csdn.net/benchuspx/article/details/148620305 —— 输出样式设为 Chinese Std GBT7714 (numeric)，可在 Tools → Output Styles 编辑。
- EndNote 插参考文献样式：https://blog.csdn.net/Time_Memory_cici/article/details/140152684 —— 默认样式 Chinese Std GBT7714 (numeric)，Hanging Indent 悬挂缩进设置。
- 以上说明：**GB/T 7714 是著录格式，但实际落 Word 要靠 Zotero/EndNote 的样式文件，双语文献要处理「等/et al.」与语言字段**。

### 1.5 IEEE 图形规范（官方文档，搜索摘要级）
- IEEE Transactions/Journals/Letters Guidelines for Author-Supplied Electronic Text and Graphics（http://www.ieee.org/documents/eic-guide.pdf）：**线图（graphs/charts/drawing/tables）600 dpi（1 bit/sample），照片/灰阶图 300 dpi（8 bits/sample），按最终印刷尺寸计**。
- IEEE Graphics FAQ（http://www.ieee.org/portal/cms_docs_iportals/iportals/publications/journmag/transactions/graphicsfaq.pdf）：EPS/PS/PDF 要嵌入字体；图表字体与字号应一致，**字号按最终印刷缩放到 8 points**。
- IEEE FAQ 还提到图形文件尺寸不大于 7.16×8.8 英寸（182×220mm，43×52 picas）——这是作者提交图形的尺寸上限。
- ⚠️ 不同 IEEE 会议要求不同：ICC 2025 页面写「分辨率 150–300 dpi，图中字号 ≥4pt」（https://icc2025.ieee-icc.org/authors/information-authors）——与期刊 600/300 不一致，**再次说明必须以目标出版物作者指南为准**。

---

## 2. 题目逻辑写法（E 方向）

> 说明：CSDN 标题类文章正文抓取多被 521 挡住，下列是**搜索摘要级**，引用时请注明。

### 2.1 标题经验（CSDN 搜索摘要级）
- 《论文写作总结》https://blog.csdn.net/m0_56382522/article/details/143403188（页面元数据也写明原文结构为 what/why/how、1–3 个创新点，标题/摘要/关键词/引言/相关工作/方法/实验/参考文献）：
  - 标题写明提出的算法/问题；
  - 词汇尽量用领域内常用词；
  - **长度 40–60 个字母之间**；
  - 表示技术时尽量用 through、with 等，**最好不用 base on**（显得简单）；
  - 示例：`DCNet: Combining dense connection and dual attention mechanisms for full waveform inversion`。
- 《为你的 SCI 论文配上一个响亮的 Title！》https://blog.csdn.net/Allenkx/article/details/130347373：
  - 多数标题不是完整句子，谓语部分常省略，但**动词会变成名词、动名词、不定式、分词或被动形式**，用来表达关键词之间的关系和研究重点；
  - 「标题党」技巧：优化 Title 的几种技巧（全文未读到）。
  - 具体技巧未读到全文，**不要转述未读到的细节**。
- 《读书笔记：科技论文写作指南》https://blog.csdn.net/luozhenghao/article/details/151727640：
  - 标题「**帽子**」可以是**首字母拼接（方法缩写）**，也可以是 **「A+B」形式**（直接在帽子中展示系统核心信息）；
  - 反例警示：**帽子炫酷但内容没创新点，审稿人期待落空，反而不利**。
- 《如何写一篇合格的论文（清华大学刘知远）》https://mapengsen.blog.csdn.net/article/details/120723126：
  - 摘要用 100–200 词简介任务与挑战、解决思路与方法、实验效果与结论（这是该文说法）；强调题目/Abstract/Introduction/结果/Conclusion 五部分。
- CSDN 问答《例文标题冗长失焦…》https://ask.csdn.net/questions/9266009：
  - 规范标题遵循「**核心对象 + 核心操作 + 必要限定**」（该回答用「铁律」措辞），例《汉语疑问代词系统的句法分布与语义极性限制》（22 字）——主干清晰、术语精准、无冗余介词结构；批评了「为主旨的…」这类逻辑混乱的介词结构。
  - 该回答称违反「准确性、简洁性与语法规范性要求」。
- 《计算机专业研究生核心能力培养(5)》https://blog.csdn.net/qq_35082030/article/details/165244408：
  - 标题让读者快速定位；**标题、摘要、引言必须讲同一件事**（标题说效率、摘要说准确率、引言语可解释性 = 失焦）。
- 《毕业论文初稿写不动，多半是选题没收敛》https://blog.csdn.net/2401_85062569/article/details/170925221：
  - 选题未收敛的三个信号：只有一个大方向、没有**可检验的命题**；
  - 一句话研究问题=四段：在什么条件下、用什么方法、解决什么具体问题、用什么指标判断成败；
  - 好选题边界能收缩（「基于大数据的物流云平台」不行，「基于 K-Means 的末端配送网点数据分析」可以）。

### 2.2 E 可用的题目逻辑框架（G 归纳，非某一来源原话）
1. 标题是论文的「名字/检索入口」：名词性短语、核心对象+操作+限定；
2. 标题、摘要、引言的**主张一致**（说同一件事、同一贡献、同一指标口径）；
3. 标题里的承诺（效率/精度/可解释）必须在摘要和结果里兑现；帽子（缩写 A+B）必须对应真实方法；
4. 长度经验：英文约 40–60 字符（经验值，不是硬标准），中文「核心对象+核心操作+必要限定」控在约 25 字以内（可参考 22 字示例，但也是例子不是规范）；
5. 关键词用领域常用词，讲技术的介词优先 through/with 而非 based on（经验）。

---

## 3. 图表与插图（F 方向）

### 3.1 Nature 官方图件规范（全文已抓，**最硬的来源**）
来源 1：http://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/
来源 2：http://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/

**尺寸**
- 印刷宽度：**89 mm（单栏）/ 183 mm（双栏）**；
- 最大高度 **170 mm**（给图注留空间）；
- 鼓励按最终合适大小提交，确保所有字体在 **5pt–7pt** 之间；制作过程可能被缩小，Nature 保留最终尺寸决定权。

**字体与文字**
- 所有文字必须**可读且可编辑**；
- 标准字体：**Helvetica 或 Arial**（sans-serif）；
- 字号：正文文本 **最小 5pt、最大 7pt**；多面板标签用 **8pt 粗体、正体（不用斜体）、小写 a,b,c…**；
- 希腊字母用 Symbol 字体；氨基酸序列用 Courier 等宽字体、单字母码、每行 50 或 100 字符；
- **不要转曲（do not outline text）**；嵌入字体（TrueType 2 或 42，不要 TrueType 3）；
- Python 用户设 `Matplotlib.rcParams['pdf.fonttype'] = 42`；
- 不要用彩色文字（高出对比度文字，>4.5 对比度；黑/白文字优先）。

**颜色与网格**
- 推荐 **RGB** 色彩空间（线上 PDF 保持 RGB；印刷时自动转 CMYK）；
- 无障碍配色：参考 Wong, B. Points of view: Colour blindness. *Nature Methods* **8**, 441 (2011)；避免红/绿组合与彩虹色标；用 keylines/keys 代替图注里的颜色描述；
- 必须有坐标轴线和刻度；所有坐标轴需标注名称并带单位（如 Data (unit)）；
- **避免**：背景网格线、多余图标与装饰、投影、图案、把文字放在杂乱图像/难读背景上、文字重叠。

**图像分辨率与比例**
- 所有**照片类图像至少 300 dpi**；在线校样最大 450 dpi；**导出章节写「图像最低 450 dpi」**（两处数字不同，需注明上下文：前者是提交要求，后者是导出建议）；
- 不要用软件「人为提高分辨率」，不会提升质量；
- 照片带比例尺时，比例尺与文字**不要压平进图像**，保留在可编辑图层；用比例尺而不是放大倍数。

**格式**
- 主图：要求**含可编辑图层的矢量文件**；首选 `.ai`、`.eps`、`.pdf`（保留全部编辑能力）；
- 可接受：分层 PSD、PowerPoint（先另存 PDF）、`.svg`（Inkscape 选 plain svg）、Excel、`.ps`；
- **不接受**：`.jpeg`、`.tiff`、`.png`、Canvas、DeltaGraph、Tex、ChemDraw、SigmaPlot、Coreldraw（这指主图投稿，**不是说正文里不能用 png 预览**）；
- 文件尽量 ≤ 50 MB，组件嵌入而非链接；面板尽量按字母顺序排、减少空白；
- Extended Data（在线补充）：RGB、**最高 300 dpi**、≤ 10 MB、`.jpeg`（首选）/.tiff/.eps；表格宽 8.9 cm 或 18 cm；文件命名 `CorrespondingAuthorSurname_EDfig1.jpg`。

### 3.2 IEEE 图形规范（官方，搜索摘要级，见 1.5）
- 线图 600 dpi 1-bit、照片/灰阶 300 dpi 8-bit（最终印刷尺寸）；字体嵌入；字号一致且缩放到最终 8pt；图形尺寸上限 7.16×8.8 英寸。
- ICC 2025 会议页写 150–300 dpi、labels ≥4pt —— 与期刊不同，**要求冲突时要看目标刊物**。

### 3.3 CSDN 绘图相关（搜索摘要级）
- 《【ACL系列论文写作指北08-图表设计规范】》https://blog.csdn.net/qq_35082030/article/details/147580040：图表连续编号（Figure 1/Table 1）+ 简洁明确标题；正文引用（As shown in Figure 2…）；自解释性（标题+必要注释让读者不看正文也能理解）。
- 《别再用 PPT 拼图了！Matplotlib 30 秒生成 4 联 SCI 子图》https://blog.csdn.net/qq_37703224/article/details/155929927：导出 600 dpi 矢量 PDF、同时保存矢量 PDF + 600 dpi PNG；提到颜色空间、字号梯度。标题含夸张营销用语（「影响因子翻倍」是修辞，不是事实）。
- 《期刊对图片要求的 tif 格式，且 dpi=600》https://blog.csdn.net/m0_54342473/article/details/156240513：代码模板 `dpi=600`，注释写「期刊要求 ≥300 dpi，推荐 600 dpi 用于印刷」。
- 《LaTeX 图片处理进阶：Photoshop 调整 DPI 与导出 EPS》https://blog.csdn.net/h6j7k8l9p0/article/details/153042062：常见要求「彩色图 300 DPI，黑白图或线图 600 DPI，格式 EPS/TIFF」；EPS 同时记录矢量与位图。
- 《Origin 画布大小设为多少才适合论文发表？》https://ask.csdn.net/questions/9299970：核心是按目标期刊格式、输出类型（位图/矢量）、字体与线宽需求来定**物理尺寸（cm/inch）而非像素值**。
- 《【科研绘图】MacOS 系统中 OmniGraffle 绘图软件实用指南》https://blog.csdn.net/qq_16763983/article/details/131676250：Mac 上绘图软件对比 Visio/ProcessOn/draw.io；按住 Shift 调整元素或线段保证水平/垂直对齐（操作技巧）。
- 《专业几何插图完全指南》https://blog.csdn.net/scilogyhunter/article/details/158852894：七种几何插图方案三大流派——代码驱动、交互式 GUI、混合；比较维度：学习曲线、几何精度、与 LaTeX 融合度、3D 能力、动态/交互性、学术出版推荐指数。
- 《AI科研绘图神器——Smart Drawio Next》https://blog.csdn.net/qq_69389234/article/details/154881020：自然语言/参考图生成可编辑 draw.io 图表；在线站需自备 API-Key；**AI 生成图需人工核验数值与标签**。
- 《关于论文撰写（插入三线表、伪代码、公式和图片）》https://blog.csdn.net/weixin_65725423/article/details/148178126：WPS/Word 插入 4 行 3 列表格填数据 → 选中表格 → 边框与底纹 → 第一行边框宽度设 0.75 磅、设下边框（三线表操作）。
- 《创建论文 Word 中的「三线表」表格样式》https://blog.csdn.net/2301_76682353/article/details/156822609：插入表格 → 表设计 → 表格样式 → 新建表格样式 → 命名三线表；整个表格上下框线 1.5 磅。
- 《【测AI】第07篇：数据可视化——Matplotlib》https://blog.csdn.net/2501_90821979/article/details/166893866：`plt.savefig("xxx.png", dpi=150)`，dpi=150 够用、印刷用 300；`bbox_inches="tight"` 裁切空白边缘。

### 3.4 工具链（lead_basics 已整理，G 补充一点）
- 数据图：Origin、MATLAB、Python(matplotlib/seaborn)、R(ggplot2)、Excel；
- 示意图：Visio、draw.io、PPT、Illustrator、TikZ；
- 本机（lead 实测）：无 Origin、无 LaTeX、无桌面 draw.io(); 有 Python + matplotlib 需确认；mermaid 只够草稿。
- **G 补充**：图内字号与分辨率是**必须写死的契约**（Nature 5–7pt/照片≥300dpi/扩展数据≤300dpi，IEEE 线图 600dpi、照片 300dpi 最终 8pt），不是「越大越好」；矢量优先，投稿主图不要 PNG/JPG/TIFF（Nature 要求）。

---

## 4. 给 D/E/F 的审计检查项（审计结果见 G_audit.md）
> 说明：本节是审计用的检查表（**产物审计的实际发现与处理记录在 G_audit.md**）。
1. **数字**：「300 dpi」「8pt」「1.5 倍行距」「≤20 词」这类，出处写清（期刊/官方/某博客经验）；不同来源冲突要注明。
2. **区分**「实测/官方规定/博客经验/我的归纳」四类；不要混写。
3. **不能写「所有期刊都要求…」**：通用规范必须让位于目标期刊作者指南（CSDN 原文的核心原则、IEEE 会议与期刊冲突实例都证明）。
4. **经验值**（如标题 40–60 字符、摘要 150–200 字）要标明是经验，不是规范。
5. 引用博客时不要转载未读到的内容（本轮多篇 CSDN 只拿到摘要，我已在上面标「搜索摘要级」）。

---

## 5. 生成式 AI 插图 / 图片的出版政策（F 方向，重点补充）

> 这条与"可调用生图插件"直接相关：如果产出的图要进论文，必须先看清目标期刊的 AI 图像政策。

### 5.1 Elsevier（已更新，页面全文已抓）
来源：https://www.elsevier.com/connect/updated-generative-ai-policies-for-journals-supporting-responsible-use-while-protecting-trust （页面日期 2026-08-18）

- **允许 AI 辅助创作"解释性图像"**：flow charts、decision trees、timelines、schematic illustrations、experimental workflow diagrams 等可以借助 AI 工具。
- **研究/数据图像从严**：不得用 AI 编造结果、发明或改动底层数据、生成不忠实于研究的图；数据可视化只有在输出直接由底层数据推导、方法可复现且明确报告时才可 AI 辅助。
- **原始研究图像**（microscopy/histology/western blots/radiology scans/patient images）：严禁用 AI 创建或修改这些代表原始观测/实验数据的图像。
- **通用生成式 AI 图像工具不得用于制作 graphical abstracts**。
- AI 生成的封面艺术（cover art）在某些情况下允许，但**需事先获得期刊编辑与出版商许可**。
- 披露：AI 使用需在投稿时的独立 AI 声明中说明；**若 AI 用于创建或编辑图像，还必须在图像图注（image caption）中披露**；图像还有格式/分辨率要求需满足。

### 5.2 Springer Nature / Nature Portfolio（搜索摘要级）
- Springer Nature 对生成式 AI 图像的总方针：**"Generally no."** 原则上不允许用于出版发表；例外范围有限（如：来自与出版商有合同关系的代理机构、制作方式合法；或文章专门讨论 AI 时直接引用的图；或基于可验证科学数据的图），且**所有允许的例外必须在图像中明确标注为 AI 生成**。
  - 来源：https://preview.springernature.com/cn/group/guidance-for-researchers-on-use-of-ai-in-publishing/27826146 （搜索摘要「Are generative AI images allowed in publications? Generally no」）
  - 来源：Springer Nature guidance（英文）：https://www.springernature.com/gp/group/guidance-for-researchers-on-use-of-ai-in-publishing/27826146
- Nature Geoscience 社论《Adapting to AI》（2024-06-12，doi 10.1038/s41561-024-01475-5，页面标题与日期已在抓取 HTML 中确认）：搜索摘要引用原文「we currently do not allow the use of AI-generated images and videos」，理由为法律与科研诚信问题未解、图像准确性与归属无法核实、版权与隐私可能被侵犯。
  - URL：https://www.nature.com/articles/s41561-024-01475-5
- Nature 2024 年的通用 AI 政策要求作者披露 AI 工具在图像创建中的使用——**但"披露"不等于"允许"**。这一区分很重要。

### 5.3 关于 arXiv 预印本综述（需辩正）
- arXiv:2603.16159《AI-Generated Figures in Academic Publishing: Policies, Tools, and Practical Guidelines》（Davie Chen，2026-03-17 提交，v1；http://arxiv.org/abs/2603.16159）是一篇单作者预印本（截至今天搜索结果未见同行评审记录），它汇总 12 家出版商政策，称 Nature Portfolio 对 AI 图"须披露、不得歪曲数据"、Cell Press 禁 AI 数据图、PLOS 较宽松等。
- **审计意见**：该预印本对 Nature Portfolio 的描述较宽，与 Nature Geoscience 社论的「currently do not allow the use of AI-generated images and videos」及 Springer Nature 的「generally no」冲突。**引用政策时不要用这篇预印本代替出版商原文**；每投一个刊，必须查该刊最新 Author Guidelines / AI Policy。
- 该文三点值得借鉴（与政策无关的做法建议）：
  1. 披露三段式：Methods 专节 + figure legend 注明 + cover letter 说明；
  2. 人工核验清单：科学准确性、视觉一致性、文字可读性、数据完整性、偏见检查；
  3. 留存生成记录：prompt、模型名与版本、日期、seed（若可用）、原始分辨率文件。
- 该文区分（可借用的概念划分，与多家政策一致）：**data figures（数据图）/ schematic figures（示意图）/ graphical abstracts（图文摘要）** 风险等级不同；**数据图不能用 AI 生成**，示意图/框架图/流程图争议较小但仍需遵守目标刊政策。

### 5.4 对"论文插图生图插件"的直接含义（G 归纳）
1. 数据图（曲线/柱状/热图/散点/误差棒）**必须由原始数据经 matplotlib/R 等脚本生成**，不可用扩散模型"画"出来；配 AI 插件也只能做配色/版式建议，不能生成数据。
2. 生成式生图只可用于概念图/示意图/图文摘要（且受目标期刊政策限制；Elsevier 可用于 flow chart/schematic；Springer Nature 一般不允许；graphical abstract 对通用生产工具禁止）。
3. 若用 AI 生成，必须保留 prompt/模型/版本/seed，并在图注披露；投稿前查目标刊作者指南。
4. 任何 AI 图都要人工核对标签、箭头、文字与科学事实，防止"看起来对但内容错"。

---

## 6. 补充 CSDN 线索（较新检索）
- 《SCI 论文插图怎么做？有这一篇文章就够了》https://blog.csdn.net/weixin_60784949/article/details/131320696 ：同篇文稿插图中文字须统一字号及字体；字体 Arial 或 Times New Roman（部分期刊接受 Helvetica、Courier）；多数 SCI 期刊插图字号在 6–12 pt 之间（搜索摘要级）。
- CSDN 问答《TIE 期刊投稿常见技术问题：图表格式合规吗？》https://ask.csdn.net/questions/9134173 ：分辨率 ≥600 dpi（位图）、字体 8–12 pt 常用 Arial 或 Times New Roman、线条粗细 0.5–0.7 pt、推荐 TIFF/EPS/高质量 PDF 矢量图（搜索摘要级；**具体刊以刊方为准**）。
- 《我做了一个面向工程与计算机论文配图的 Codex Skill：engineering-figure-banana》https://blog.csdn.net/m0_56863463/article/details/160113631 ：明确把**概念图/结构图**与**精确定量图**分开处理；概念图/结构图适合走图像模型（搜索摘要级）。
- 《word 文档格式规范（论文格式规范、word 格式、论文格式、文章格式、格式 prompt）》https://dontla.blog.csdn.net/article/details/148286289 （全文已抓）：一份中文 Word 格式 prompt —— 中文字体宋体小四、英文 Times New Roman 12pt、标题黑体；1.5 倍行距（段前段后 0 行）；A4 默认边距（上下 2.54cm，左右 3.17cm）；正文两端对齐；首行缩进 2 字符；一级标题黑体四号居中、二级黑体小四左对齐、三级楷体/仿宋四号左对齐；摘要标题黑体小四居中、正文宋体小四首行缩进 2 字符；关键词宋体小四加粗逗号分隔；参考文献标题黑体小四居中、正文宋体小四悬挂缩进 2 字符；图表标题宋体五号居中、编号「表1/图1」；公式 Times New Roman 12pt 居中、编号右对齐；长文可加页眉（文章题目）页脚（阿拉伯数字页码）。**这是某博客的常用格式约定，不是国标，也不等于任何特定期刊要求。**
- 《如何撰写让审稿人眼前一亮的 Related Works？》https://blog.csdn.net/aladdinedu/article/details/157249724 ：related works 常被写成"形式化任务"；应厘清技术路线演进逻辑、在每一类中提及近 1–2 年重要进展（搜索摘要级）。
- 《IEEE Transactions 风格补充材料（Word）快速排版教程》https://blog.csdn.net/bit_hxz/article/details/152556973 ：图题标注可用「Fig. 1. …」、Caption 样式统一（搜索摘要级）。
- 《IEEE Journal LaTeX Template 笔记》https://blog.csdn.net/weixin_42269064/article/details/143556896 ：`\label` 需在 `\caption` 之后或之内；表 caption 在表格前；表题大小写规则（冠词、并列连词与大多数介词小写，除非首词或末词）（搜索摘要级）。
- 《LaTeX 论文投稿避坑指南：从 Overleaf 配置到三线表自适应》https://blog.csdn.net/weixin_30352645/article/details/96228028 ：投稿前检查清单：交叉引用（图/表/公式）、参考文献格式、图片分辨率 300dpi、是否用期刊 .cls、补充材料单独打包、作者信息完整（搜索摘要级）。
- 《科研绘图配色神器：CNScolor 开源项目实战指南》https://blog.csdn.net/garlic/article/details/155116231 ：宣称参考 CNS 配色；设计原则：色盲友好（避免红绿同时高对比）、印刷安全（CMYK 值）、视觉权重平衡（搜索摘要级；属第三方项目，非官方规范）。
- 《Matplotlib 默认配色太单调？教你5种自定义图表颜色的实战技巧》https://blog.csdn.net/svm4gardener/article/details/154679408 ：学术论文图表配色需黑白打印友好、色盲友好、符合期刊格式；示例用 seaborn colorblind/viridis（搜索摘要级）。
- 《Origin 数据分析与曲线绘制实战详解》https://blog.csdn.net/weixin_28939623/article/details/152367900 ：误差棒图展示均值与标准误（SE），添加连线与星号（*/**/***）表示显著性水平（搜索摘要级；显著性标注须遵循统计方法，不是随手加）。
- 《最后一块拼图，BraTS_2021 Unet++实战》https://blog.csdn.net/2501_91531642/article/details/152712730 ：误差棒表示均值与 95% CI，并标注数值（搜索摘要级）。
- 《【图像超分】论文复现：Pytorch 实现 SRCNN》https://blog.csdn.net/qq_36584673/article/details/138836834 ：绘制 Epoch 与 Loss/PSNR/SSIM 关系曲线图；《FSRCNN》https://blog.csdn.net/qq_36584673/article/details/138943167 ：在 Set5、Set14、BSD200 计算平均 PSNR/SSIM 并可视化超分结果与 bicubic 对比（搜索摘要级；对应本工作区语料里的图像超分论文插图类型）。
- 《论文写作篇#3：YOLO 改进模块的结构框图画法，推荐使用 draw.io》https://nanhubrain.csdn.net/6a01770d7f02897f8875983b.html ：draw.io 与 Visio 比较，模板多；PPT 亦可画网络结构图；强调输出高分辨率图像（搜索摘要级）。
- 《科学论文中的图注》Blog 系列（OFA-Image-Caption 两篇）https://blog.csdn.net/weixin_36369848/article/details/158867886 、https://blog.csdn.net/weixin_42230607/article/details/159219205 ：图注句式通常以「Figure X.」开头直接陈述内容；自动生成的图注必须人工审阅润色并核对内容（搜索摘要级）。

---

## 7. 规范原文证据库（已下载/提取的原文，供 D/E/F 与 lead 引用）

> 原件在 `G_src\`，文本提取在同名 `.txt`。**这是本轮最硬的证据**，优先于 CSDN 与博客经验。

### 7.1 GB/T 7713.2—2022《学术论文编写规则》（2022-12-30 发布，2023-07-01 实施）
- 下载镜像：http://zgbjyx.alljournal.net.cn/download_upload_file.aspx?file_name=/uploadfile/news_images/zgbjyxzz/2024-02-29/%e5%ad%a6%e6%9c%af%e8%ae%ba%e6%96%87%e7%bc%96%e5%86%99%e8%a7%84%e5%88%99+(1).pdf （本机 `G_src\gbt7713_2_2022.pdf`，16 页；lead 给的清华链接已 404）
- **4.2.1 题名**：「题名是论文的总纲……应使用标准术语、学名全称、药物和化学品通用名称，不应使用广义术语、夸张词语等。」「为便于交流和利用，题名应简明，**一般不宜超过 25 字**。为利于国际交流，论文宜有外文（多用英文）题名。」副题名允许的三种情况：语义未尽补充说明；成果分几篇/分阶段报道以不同副题名区别；其他有必要引申说明者。**未规定副标题用「——」还是「：」**。前言写明旧版「20 字」已改为「25 字」。
- **4.2.3 摘要**：「摘要的内容通常包括研究的目的、方法、结果和结论。宜采用报道性摘要，也可采用报道/指示性摘要、指示性摘要。**报道性摘要可采用结构式**。」「摘要中可以有数学式、化学式、插图、表格等，但不应含有数学式、化学式、插图、表格、参考文献等的**编号**，不宜使用非公知公用的符号和术语。对摘要中首次出现的非公知公用的简称、外文缩略语和缩写词，应给出全称、中文翻译或解释。」「**中文摘要的字数**，原则上应与论文中的成果多少相适应，在一般情况下，**报道性摘要以 400 字左右、报道/指示性摘要以 300 字左右、指示性摘要以 150 字左右为宜**。中文摘要、外文摘要内容宜对应，为利于国际交流，外文摘要可以比中文摘要包含更多信息。」撰写应符合 GB/T 6447。
- **4.2.4 关键词**：「论文应有**关键词**。关键词是为便于文献检索从题名、摘要或正文部分选取出来用以表示论文主题内容的词或词组。关键词要有检索意义，**不应使用太泛指的词，例如“方法”“理论”“分析”等**。关键词的撰写应符合 CY/T 173 的规定。关键词宜从《汉语主题词表》或专业词表中选取……为利于国际交流，宜标注与中文对应的外文（多用英文）关键词。**每篇论文以选取 3 个～8 个关键词为宜**。关键词宜置于摘要之后。」
- **5.3 正文**：章节标题一般不宜超过 15 字；章节编号宜用阿拉伯数字，不同层次数字之间用下圆点相隔，末位数字后不加点号（如 1.1）；「引言」若不写则可不编章编号 0。
- **5.4 插图**：插图应有图题，置于图编号之后，空 1 个汉字间隙，图编号与图题居中置于**图的下方**；图注或说明多条并需编号时用阿拉伯数字加后半圆括号或圈码；插图宜紧置于首次提及该图编号的正文之后，「先见文字后见图」。插图、表格、数学式一律用阿拉伯数字分别依序连续编号。
- **5.5 表格**：表格应有表题，置于表编号之后，空 1 个汉字，**表编号和表题应居于表格顶线上方**，宜居中排；表注在表下方。表格宜紧置于首次提及该表编号的正文之后；转页接排需在续页表格上方加「表 X（续）」或「续表」，并重复表头。
- **5.2 编排格式**（附录 B 资料性）：中文题名小 2 号黑体；作者姓名小 4 号楷体；单位及通信方式小 5 号宋体；中文摘要、关键词「引题小 5 号黑体，内容小 5 号仿宋」；英文题名 4 号黑体；英文作者姓名 5 号宋体；英文单位小 5 号宋体；英文摘要、关键词「引题小 5 号黑体、内容小 5 号宋体」；引言/主体/结论的章编号和标题小 4 号黑体；节编号和标题 5 号黑体；正文 5 号宋体；插图、表格编号和标题小 5 号黑体；表格内容、表注和图注小 5 号宋体；参考文献引题（及章编号）小 4 号黑体、内容小 5 号宋体；附录编号/标题小 4 号黑体、内容 5 号宋体。（**附录 B 是「资料性」，参考用，不是强制**）

### 7.2 GB/T 6447—86《文摘编写规则》（网页全文已抓）
- URL：https://qks.usc.edu.cn/info/1009/1316.htm
- 4.2：报道性文摘和报道/指示性文摘一般以 400 字左右为宜；**指示性文摘一般以 200 字左右为宜**（注意：GB/T 7713.2—2022 已改为指示性 150 字左右，以 2022 为准）。
- 5 要素：5.1 目的、5.2 方法、5.3 结果（「实验的、研究的结果，数据，被确定的关系，观察结果，得到的效果，性能等」）、5.4 结论、5.5 其他。一般对报道性文摘 5.2/5.3/5.4 宜写详细，5.1/5.5 可简单；指示性文摘 5.1 宜详细。
- 6 注意事项：6.1 客观如实，不加主观见解；6.2 着重反映新内容与作者特别强调的观点；6.3 排除本学科已成常识的内容；6.4 **不得简单地重复题名中已有的信息**（对象是摘要，不是关键词）；6.6 结构严谨、表达简明、**一般不分段落**；6.7 **要用第三人称的写法**，不必使用「本文」「作者」等作为主语；6.8 除证实/否定他人著作外不用引文；6.11 缩略语、略称、代号除相邻专业读者也能清楚理解外，**在首次出现处必须加以说明**。
- 附录 A.1.2 专门给出「**要素倒置型**报道性文摘」（先结果/结论后方法）——证明要素顺序不固定、无「首句必须背景」的规定。

### 7.2b ⚠️ GB/T 6447—2025《文献摘要编写规则》已替代 1986 版（2026-02-01 实施）
- **发布/实施**：2025-08-01 发布，**2026-02-01 实施**，全部代替 GB/T 6447—1986《文摘编写规则》；标准名称由《文摘编写规则》改为《文献摘要编写规则》；全国标准信息公共服务平台状态「现行」（搜索摘要级）。
- **人称（6.1.3，原文见下）**：「一次文献作者编写并作为文献的一个有机组成部分的摘要，**既可采用第三人称，也可采用第一人称**，如『我们』『笔者』『本文』等；由一次文献作者之外的第三方人员编写的**二次文献摘要，应采用第三人称**。」
  - 来源：北京师范大学出版科学研究院《〈文献摘要编写规则〉（新标准）解读说明》（2026-09-01 页面已抓，含 6.1.3 与背景）https://pub.bnu.edu.cn/jzyg1/b389dcddae894bbc817dd2c22ada5230.html ；《编辑学报》摘登 PDF（搜索摘要级）http://bjxb.cessp.org.cn/ch/reader/create_pdf.aspx?file_no=20250425&flag=1&journal_id=bjxb&year_id=2025
  - 解读指出：旧 1986 版「**不必使用**『本文』『作者』」长期被误读为「**不应使用**」，形成「摘要都应第三人称」的固有理念；新标准明确允许第一人称。
- **篇幅（4.1/4.2，搜索摘要级）**：「摘要的篇幅长短宜根据文献的内容、类型、学科领域、信息量及获得的难易程度和实际需要确定，**其中文献的内容是决定性因素**」；「摘要的字数**宜**与文献中的成果多少相适应，通常报道性摘要以 400 字左右、报道-指示性摘要以 300 字左右、指示性摘要以 150 字左右**为宜**；视频摘要播放时长以 2 min~5 min 为宜。」→「宜」为推荐型条款，**不是硬上限**。
- **其他**：6.1 一段式摘要（6.1.3 人称）；学位论文/科技报告摘要可按 GB/T 7713.1/7713.3 另页编排，既可分段也可不分段；学术论文除需另行居中排的数学式/化学式/插图或表格外**不宜分段**（7.8）。**旧 1986 版 6.4/6.6/6.7/6.8/6.11 的对照（已按正式版全文核对）**：6.7 人称→**6.1.3**；6.6 不分段→**6.1.2 + 7.8**；6.4 不重复题名→**7.3**；**6.8「除证实/否定他人著作外不用引文」在 2025 版不存在**——现行 7.7「摘要中可有数学式、化学式、插图、表格、参考文献等，但不应含有其编号；插图按 CY/T 171、表格按 CY/T 170」；6.11 缩略语→**7.6**。
- **2025 正式版全文（11 页，G 已取到：G_src\gbt6447_2025_full.pdf / .txt，来源 ECNU 站点 PDF 与 BNU 解读）已逐条核对到**：4.1–4.3、5.1–5.4、6.1.1–6.1.3、6.2.1–6.2.3、6.3、6.4、7.1–7.12。要点补充：**6.1.2 一段式摘要短文段首应有「摘要」2 字**；6.2.3 结构式段首「摘要」与目的/方法/结果/结论可用黑体或【】/[] 标识；7.1 摘要客观/独立/自明、二次摘要遇一次文献原则错误应加「摘者注」；7.2 排除常识；7.4 语言文字/标点 GB/T 15834/数字 GB/T 15835；7.5 量和单位 GB 3100/3101/3102；7.6 科技名词 CY/T 119 + 非公知符号/术语/简称/外文缩写首次给全称/中文翻译或解释；7.7 见上；7.8 位置与分段（见上）；**7.9 学术论文写外文摘要时应同时把题名、作者姓名、作者单位、关键词译成外文并与摘要整体连续编排；中文刊外文摘要宜在中文摘要后（或文末），外文刊中文摘要在外文摘要后（或文末）**；**7.10 二次文献摘要单独呈现时应标明一次文献题名/作者/单位/关键词 + 获取完整版的方法和路径**；**7.11 集中刊登在学术期刊摘要页上的摘要应逐条附加必要著录事项**；**7.12 视频摘要宜用增强出版元素（二维码/网址链接等）标注**。
- **效力链**：GB/T 7713.2—2022 4.2.3 引「GB/T 6447」（不注日期）→ 应按现行 GB/T 6447—2025 执行；旧 1986 版仅可作历史引用（标「已废止」）。
- **G 的处理**：2026-12-14 19:45–19:55 已告知 E 与 D：所有仍按 1986 版「第三人称、不用我们」/旧条款号 6.4/6.6/6.7/6.8/6.11 的条文与出处必须改 2025（E 已改 writing_rules/prompt-pack/E_title_logic；D 的 paper-zh/format_presets 已改）；期刊若另要求第三人称（如《环境与健康杂志》2025 摘要要求、《山西医药杂志》2025 摘要要求，搜索摘要级）从刊。
- **期刊摘要字数实例（搜索摘要级）**：《水文化》200—300 字；《国土资源科技管理》200～300 字；《中华肿瘤防治杂志》300 字左右；《环境与健康杂志》论著 400 字以上（下限）；《中国社区医师》300 字左右——说明国标是推荐档位，**硬上限/下限由各刊规定**。
- **正式版全文来源**：http://www.xb.ecnu.edu.cn/_upload/article/files/2a/66/dbc8885341fb912b779f598aad01/34e5b435-52a0-415d-b571-84b753407773.pdf （教学单位站点上的 GB/T 6447—2025 PDF；11 页；G 已核封面/发布实施日期/代替 1986/目次/全文）；BNU 解读与全国标准平台作为二级印证。

### 7.3 CY/T 173—2019《学术出版规范 关键词编写规则》（PDF 全文已抓）
- PDF：https://xuebaobangong.jmu.edu.cn/zkb/Upload/Park/92e499c0-6699-4efc-9218-9a69eb9b0f29.pdf
- 4.2 关键词应准确并充分揭示论文主题内容，重要的可检索内容不应遗漏；4.3 **宜选择 3～8 个**；4.4 **学术论文应编写英文关键词**；5.1 重点审读题名、摘要、段落标题和结论等；5.2 **不应仅依据题名进行主题分析**；6.1 核心主题因素应作为必要因素标引；7.1 应选择明确表达主题概念的词或词组；7.2 应选择学科领域内公认的规范术语（符合 CY/T 119）；7.3 作品名称作关键词加书名号；7.4 特定含义词加双引号；8.1 按反映主题的重要性排序（核心主题因素关键词排前）；8.2.2 关键词之前宜加「关键词」字样并加冒号；8.2.3 关键词之间宜用分号隔开，最后一个后面不加标点符号；宜置于摘要之后。
- **未找到**「关键词避免与题名重复」的原文。

### 7.4 CY/T 170—2019《学术出版规范 表格》（PDF 全文已抓）
- PDF：http://www.fyxzz.cn/fileup/1004-5619/ITEM/20230403110345.pdf （`G_src\cyt170_2019_table.pdf`）
- 标准规定学术出版物表格的分类、构成、内容要求和编排要求；包含**三线表**分类与多层表头层级要求（横表头第二/第三层级加细横线分隔；纵表头第二/第三层级宜依次右缩一字）。文本提取有 OCR 噪声，引用前回原 PDF 核页。
- 建议 D 在写三线表规范时直接查此标准原文。

### 7.5 CY/T 171—2019《学术出版规范 插图》（PDF 全文已抓）
- PDF：https://xuebaobangong.jmu.edu.cn/zkb/Upload/Park/ad686063-0a10-4281-8382-7d0c6fa43290.pdf （`G_src\cyt171_2019_illustration.pdf`）
- 4.2 按内容分：坐标曲线图、结构示意图、工作原理图、流程图和地图等；4.5 按颜色分单色/双色/多色；插图一般由图、图号、图题、图注构成。
- 5.2.2.1 正文中提到的插图应编号，并在正文中用同一编号提及；5.2.2.2 全文依序编号（「图1」「图2」）或分章依序编号（「图1-1」或「图1.1」）；5.2.2.3 **期刊论文宜全文依序编号**，图书宜分章依序编号；5.2.2.4 只有一个插图时仍应编号；5.2.2.5 分图宜用字母编号；5.2.2.7 插图编号方式应与正文中表格、公式编号方式一致。
- 5.2.3 插图**宜有图题**，准确简明阐释插图内容；5.2.4 图中未能表达又需要表达的信息应在图注说明（图元注/整图注）。
- 6.2 插图应具有**自明性、简明性、科学性和艺术性**；6.5 坐标曲线图坐标轴、标值线画法规范，标目/标值/坐标原点标注完整、规范、统一；定性变量原点用字母「O」并画增量箭头；已有标值线与标值时原点用阿拉伯数字「0」或实际数值，不宜画增量箭头；标目与坐标轴平行、居中排印在坐标轴与标值外侧，形式为「量的符号或名称/单位符号」；6.12 同一书/刊中图号、图题、图注写法和格式应统一。
- 7.2.1.1 **图号和图题一般应置于图的正下方**；7.2.1.2 图号置于图题之前，与图题之间留一字空；7.2.1.3 图号图题排字宽度不宜超过图宽，图题转行应从意义相对完整的停顿处转行；7.2.1.4 图号图题字号宜小于正文字号；7.2.2 图元注置于图号图题上方，整图注置于图号图题下方；图注字号宜小于图题字号或字体轻于图题用字。
- 7.3.3/7.3.4 分图转页接排规则（首末页排图号图题、可选重复并加「（续）」等）。
- **注意**：CY/T 171/170 是**新闻出版行业标准（推荐性）**，非国标；期刊可有自己的规定。

### 7.6 IEEE Editorial Style Manual for Authors（Updated 29 July 2024 © 2024 IEEE，67 页，全文已抓）
- 下载：http://journals.ieeeauthorcenter.ieee.org/wp-content/uploads/sites/7/IEEE-Editorial-Style-Manual-for-Authors.pdf （`G_src\ieee_style_manual_2023.pdf`）
- **题名大小写（p4）**："In the title, all nouns, pronouns, adjectives, verbs, adverbs, and subordinating conjunctions (If, Because, That, Which) should be capitalized. Capitalize abbreviations that are otherwise lowercase (i.e., use DC, not dc or Dc) except for unit abbreviations and acronyms. Words that are small cap in body text should be regular text and use initial caps in the titles (e.g., ON-OFF). Articles (a, an, the), coordinating conjunctions (and, but, for, or, nor), and most short prepositions are lowercase unless they are the first or last word. Prepositions of more than three letters (Before, From, Through, With, Versus, Among, Under, Between, Without) are capitalized. Detailed equations are discouraged in titles."
- 示例（p4）：`Nonlinear Gain Coefficients in Semiconductor Lasers: Effects of Carrier Heating`；`Geoscience and Remote On-Off Lidar Exploration`；`Self-Pulsation in an InGaN Laser—Part I: Theory and Experiment`。
- **摘要（p5、p10）**："The sections of an article should generally be written in the following order: 1) Title Page … 2) **Abstract, must be one paragraph and between 150 to 250 words.** 3) Index Terms …"；"Every published article must contain an Abstract… Abstracts must be a single paragraph. … it must be an accurate, standalone reflection of the contents of the article. They shall not contain numbered mathematical equations, numbered reference citations, nor footnotes."
- **Index Terms（p10）**：所有文章必须有 Index Terms；按字母顺序排列，作为摘要部分的最后一段；首词大写；缩写定义放在括号中（如 "computer-aided system engineering (CASE)"）。
- **Acronyms（p20）**："Define acronyms the first time they appear in the Abstract as well as the first time they appear in the body of the article, written out first as part of the sentence, followed by the acronym in parentheses."
- 全文检索**没有** first person / active voice / tense 的摘要规定；Acknowledgement 要求第三人称（p?）。
- 结论：IEEE 官方可引的摘要硬规=**150–250 词、单段、不得有编号公式/编号参考文献/脚注**；题名大小写规则完整；**题名词数上限、时态、人称无官方规定**。

### 7.7 Preparation of Articles for IEEE TRANSACTIONS and JOURNALS (2022)（全文已抓）
- 下载：https://sscs.ieee.org/images/files/Transactions-template-and-instructions-on-how-to-create-your-article-formatted_4.pdf （`G_src\ieee_prep_trans_journals_2022.pdf`）
- 题名："Titles should be written in uppercase and lowercase letters, not all uppercase. Avoid writing long formulas with subscripts in the title; short formulas that identify the elements are fine (e.g., 'Nd–Fe–B'). Do not write '(Invited)' in the title."；"In the title, all variables should appear lightface italic; numbers and units will remain bold."
- 摘要："Abstracts must be a single paragraph."；"must be an accurate, stand-alone reflection of the contents of the article. They shall not contain displayed mathematical equations, numbered reference citations, nor footnotes."；"They should include three or four different keywords or phrases"；"Index Terms—Enter keywords or phrases in alphabetical order, separated by commas."
- 缩写："Define abbreviations and acronyms the first time they are used in the text, even after they have already been defined in the abstract. Abbreviations such as IEEE, SI, ac, and dc do not have to be defined. … **Do not use abbreviations in the title unless they are unavoidable (for example, 'IEEE' in the title of this article).**"
- 结论："A conclusion section is not required. Although a conclusion may review the main points of the article, do not replicate the abstract as the conclusion. A conclusion might elaborate on the importance of the work or suggest applications and extensions."

### 7.8 IEEE Author Center "Structure Your Article"（搜索摘要级）
- URL：https://journals.ieeeauthorcenter.ieee.org/create-your-ieee-journal-article/create-the-text-of-your-article/structure-your-article/
- 摘要片段：Title "should be specific, concise, and descriptive to help readers decide if they should read the full article. Use keywords and short phrases to describe the article's content in as few words as possible. Avoid terms such as 'new' or 'novel' since the reader already knows that your research is new and worthy of publication."；Abstract 里有 "without abbreviations, footnotes, references, or mathematical equations"；Keywords 需相关、具体。

### 7.9 其他权威二级来源
- CASRAI《Title Case vs. Sentence Case》（全文已抓）：主要格式均把冒号后副标题首词大写；IEEE 出版物正文标题通常 Title Case；不同出版商 house style 不同（Nature 系列用 sentence case）。URL：https://casrai.org/guides/title-case-vs-sentence-case-manuscript-capitalisation
- Nature-family《Communications Psychology》style guide（搜索摘要级）：题名 ≤15 词，避免缩写；摘要结构 Background/Methods/Results/Conclusions；禁止 hyperbole/novelty claims（novel/unprecedented/remarkable）。URL：https://www.nature.com/documents/commspsychol-style-formatting-guide-accept.pdf
- 《智能化农业装备学报（中英文）》投稿要求（搜索摘要级）：中文题名严格限制 20 字内，超出可用副标题，副标题前加破折号置于正标题下方；英文副标题前为冒号。URL：https://castjournals.cast.org.cn/joweb/znhnyzbxb/CN/guide
- 《廉政研究》征稿说明（全文已抓）：正标题与副标题之间用破折号「——」。URL：https://hdlz.hnu.edu.cn/info/1013/1214.htm
- 《地理教学》投稿规范（搜索摘要级）：副标题加破折号「——」。URL：https://dljx.ecnu.edu.cn/attached/file/20250406/20250406071246_64.pdf

---

## 8. D/F 轮证据、来源可用性与本机核查（2026-12-14 晚）

### 8.1 来源可用性（含坏资料处理）
- **已处理（lead/B 指出）**：
  - `G_src\IEEEtran_HOWTO.pdf` 首次下载实为 HTML（头字节 `<!DOCTYP`），已从 CTAN 重下：`https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran_HOWTO.pdf` → 671,626 bytes，PDF-1.4，28 页；`G_src\IEEEtran_HOWTO.txt`（154,253 字符）已重新提取，可引。
  - `G_src\ieee_stylemanual_old.pdf`、`G_src\ieee_style_manual_ieeeorg.pdf` 确为 0 字节，已删除（G 自己的文件）。
- **可用性表**：
  | 文件 | 状态 | 用途/限制 |
  |---|---|---|
  | `gbt7713_2_2022.pdf/.txt` | 可用（16页，文字提取有 OCR 乱码） | GB/T 7713.2—2022 题名/摘要/关键词/图表位置等条文的依据；引用时避开乱码段 |
  | `gbt7714_2015.pdf` | **扫描版**，pypdf 只抽到约 1877 字符 | 不能用于逐条引用；引用改走二次来源（JSCB/SSTX/BNU 页面）并注明 |
  | `cyt173_2019.pdf/.txt` | 可用 | 关键词规则 |
  | `cyt170_2019_table.pdf/.txt` | 可用（轻微 OCR 噪声） | 表格/三线表/表题表注位置规则 |
  | `cyt171_2019_illustration.pdf/.txt` | 可用 | 插图编号/图题/图注/串文通栏/随文编排规则 |
  | `ieee_style_manual_2023.pdf/.txt` | 可用（实为 2024-07-29 版，67 页） | 题名大小写/摘要 150–250 词/Index Terms 字母序/缩写/图题/表题/引用/许可 |
  | `ieee_prep_trans_journals_2022.pdf/.txt` | 可用 | 2022 模板文字（Titles/Abstract/Index Terms/缩写/结论） |
  | `IEEEtran.cls` + `IEEEtran_HOWTO.pdf/.txt` | 可用（CTAN 重下） | 类参数（twocolumn/parindent 1em/columnsep 1pc/textwidth 43pc/textheight 58pc/默认选项） |
  | `TQE_template_v4.pdf/.txt` | 可用 | IEEE 模板实例：图字体清单、300/600 dpi 等 |
  | `gbt6447`（网页全文） | 可用（南华大学期刊社转载） | 文摘要素/字数/第三人称/不重复题名/缩略语说明 |
  | IEEE Reference Guide | **官方 URL 今天 404**（`.../IEEE-Reference-Guide.pdf` 及 `...-Online-v.04-20-2021.pdf`） | 改引 IEEE Manual References 章节 + Cornell CHEC 转述（二级） |
  | IEEE Access 官方模板页 | Cloudflare 403，未取到模板原件 | Access 参数只能引官方文字（搜索摘要级）+ D 的 PDF 实测 |
  | IEEE Access/Overleaf 模板 PDF | 搜索摘要级 | 摘要 150–250 词等 |

### 8.2 本机环境（G 实测，2026-12-14 19:10）
- **TeX Live 2026 存在**：`D:\texlive\2026\bin\windows\` 有 `pdflatex.exe`、`xelatex.exe`、`lualatex.exe`、`pdftoppm.exe`、`pdffonts.exe`、`pdfinfo.exe`；`pdflatex --version` → `pdfTeX 3.141592653-2.6-1.40.29 (TeX Live 2026)`。**lead_basics「LaTeX 未见安装」已过时，须更正。**
- **matplotlib 3.11.2 / Pillow 13.0.0**：`PYTHONPATH=D:\dsh-local\tools\pydeps` 下 import 成功（G 实测）。`C:\Windows\Fonts\msyh.ttc`（19.7MB）、`msyhbd.ttc`、`msyhl.ttc` 存在。
- **pylibs**：`pdfplumber 0.11.11`、`pymupdf 2.2`、`pdf2docx 0.5.13`、`networkx 3.7`、`pypdf 7.3.1`、`python-docx 1.2.0`、`Pillow 13.0.0`、`numpy 2.5.5`、`lxml 6.2.1`、`fontTools 4.69.1`、`opencv-python-headless 5.1.0.95`、`psutil 7.2.2` 等。→ **D 的「pdfplumber 未安装」有误**。
- 结论：数据图（matplotlib）+ 示意图（TikZ/LaTeX 或 matplotlib）+ 检查（pdffonts/PyMuPDF/pdftoppm）链路完整；Origin/GraphPad/Illustrator/draw.io 桌面/Inkscape 均不是必须。

### 8.3 IEEEtran 的版式参数（官方 cls 源码，全文已抓）
- 默认：`letterpaper, 10pt, twocolumn, oneside, final, journal`（cls 374 行）；compsoc 时 `\parindent 1.5em`，否则 `1.0em`（1708–1711）；`\columnsep 1pc`（1734）；`\textwidth 43pc`（2×21pc+1pc，1735）；`\textheight 58pc`（≈696pt，1722）；`\footskip 0.4in`（1702）；默认 `\IEEEsettopmargin{t}{58pt}`（1726）。
- HOWTO：`onecolumn` 只用于 draft，IEEE 总是双栏（303–307 行）；作者不应手改 margins/spacing（1899–1900 行）。
- 解释：D 测的 9.9pt ≈ 1em（10pt 正文）→ IEEEtran 正文首行缩进；19.7pt ≈ 2em，不是 IEEEtran 正文缩进（更像中文 2 字符缩进/其他块）。IEEE Access 用自己模板，不能套 IEEEtran 参数。
- IEEE Access：官方要求双栏、单倍行距、使用 Access 专用 Word/LaTeX 模板（搜索摘要级）；与 IEEEtran 不是同一模板。

### 8.4 Word 分节/双栏、公式编号（官方/实测）
- Microsoft Support：section break（分节符）可让文档不同部分用不同栏数/版式；Microsoft Q&A 接受答案：同段居中+右对齐用「居中制表位+右对齐制表位」或「无边框两列表格」。
- G 实测 python-docx 1.2.0：段落 tab_stops Center(3.25in)+Right(6.5in)、run("\t")+OMML `m:oMath`+run("\t(1)") 存入后重读成功（`G_src\test_docx_omml.py` → `has_oMath=True has_tabstops=True reload_ok=True`）；**未做 Word/WPS 渲染验证**，D/F 落地须在 WPS 实测。
- 说明：python-docx 无原生公式 API，OMML 需手写/转换；这不是「不能用 python-docx」，而是需 XML 注入 + 视觉验收。

### 8.5 Word 语料性质（G 独立核查）
- 脚本 `G_src\audit_docx_origin.py`，结果 `G_src\audit_docx_origin.txt`：26/26 docx 无 Heading 样式（document 中无 pStyle=Heading，styles 中 Heading 0 个）；26/26 无 docProps/app.xml 的 Application；每篇 8–252 个 `w:sectPr`；同文件 `w:cols w:num` 混 1/2/3/4；`w:pgMar` 常见 0/1/7 twips；`txbxContent` 0–542；无 altChunk。→ **确为 PDF→Word 转换/重排产物，不是原期刊版面**。版面参数以 PDF 为准，Word 仅文字/结构参考。

### 8.6 图题/报告规范/复用/图表选择（F 轮）
- **Nature 图注**（搜索摘要级）：Brief guide for submission to Nature：每条 legend `<250 words`，以 brief title sentence 开头，继续描述 what is depicted（不复述 results/methods），详细到可脱离正文理解；Nature 另一 formatting 文档：不得含 methods 细节、≤100 words（版本/文档差异，按目标刊最新指南）。
- **误差棒/样本量**（Nature Portfolio Reporting Summary 示例，搜索摘要级）：图注提供精确 n（数字非范围）、误差棒定义（SD/SEM）与中心量（mean/median）；箱线图定义 min/max/centre/box/whisker/percentile；n<3 的统计/误差棒须删；技术重复除非有理由不画误差棒；n≤5 建议画个体点。写图注。
- **数据/代码可用性**：Nature Climate Change 社论（2025，搜索摘要级）：相关稿件必须含独立 data availability 与 code availability statement；Nature 系列支持公开存数据/代码，可存公共仓库或补充材料，仅按需提供须解释。PLOS 有 Data/Code Availability 政策。
- **复用许可**：
  - Elsevier 期刊指南（搜索摘要级）：已发表图/表需随稿提交版权方许可信；图注/表注末尾写 "Reprinted with permission" + 参考文献号；作者负责 print/electronic 权利。
  - Wiley Advanced Materials（搜索摘要级）：「Adaptation」=对已发表图的增删/重标/重组；CC-BY 无需许可但须署名（"Reproduced under terms of the CC-BY license..."）。
  - OSAP 图许可指南（搜索摘要级）："Adapted from [17]" is fine；permission lines 放 caption 末尾；各出版商有固定模板。
  - IEEE Manual p15（全文已抓）：复用 IEEE 已发表图需向 IEEE Xplore 申请许可；给原始出处完整信用 + 作者同意（courtesy）；图注末尾加原文献编号。
- **图表选择/禁忌**：
  - PLOS Ten Simple Rules for Better Figures（2014，全文已抓，doi:10.1371/journal.pcbi.1003833）：Rule 4 图注非可选；Rule 5 别信默认；Rule 6 颜色（除非有理由，不用 jet/rainbow；按数据选 sequential/diverging/qualitative；考虑色盲）；Rule 7 不要误导（用 pie/3D 比较数量是 wrong by design）；Rule 8 避免 chartjunk；Rule 9 message trumps beauty。
  - Nature 图件规范（全文已抓）：避免背景网格线/阴影/图案/装饰图标/彩色文字；坐标轴有轴线和刻度并标名称与单位；用 WCAG 可访问配色（Wong 2011）；避免红绿与 rainbow。
  - UK Government Analysis Function《Data visualisation: charts》（搜索摘要级）：一般不推荐 dual axis charts，易误导，最好拆开或清楚注释。
- **中文插图位置/跨栏**：CY/T 171 7.1.1 排在首次提及图号的正文之后、不宜截断自然段、不宜跨章节编排；7.3.1.1/2 宽≤版心 1/2 宜串文、>1/2 宜通栏；7.3.2 可卧排；GB/T 7713.2 5.4.5 先见文字后见图。（"宜/一般应/可"是推荐性措辞，CY/T 171 为推荐性行业标准。）
- **图内字号中文**：无全国统一下限；期刊实例：《铁道建筑技术》图中文字不小于 6 号字（约 8 磅）、上下角标 4 磅、图序图题图下方小 5 号黑体（搜索摘要级）；《科学技术与工程》图中文字最小 6 号字（中文 6 号宋体、数字英文 Times New Roman 7 磅）（搜索摘要级）。6 号≈7.5pt、小五=9pt 等为常见出版字号换算。
- **图/表题**：IEEE Manual p14–15：Fig. 1. 句点+em space+题文、首词大写、不以 A/An/The 起、Fig. 在句首也用、分图 (a)(b) 先标注；表题 TABLE I（罗马数字）居中表上方、描述居中其下、末尾一般无句号、倒金字塔；p15 复用许可。
- **《企业数字化转型》图 2 实查**：原 PDF 第 11 页（印刷页 44）：「图 2　数字技术普及度」+「注：……图中条形图的长度基于每类数字技术的最大普及度标准化而来……因此不同数字技术的条形图不可相互比较。」→ 原刊是条形图，不是表格编号成图（证据 `G_src\jin_fig2_b.txt`）。

### 8.7 结论：新增可引用的主要 URL
- CY/T 171: https://xuebaobangong.jmu.edu.cn/zkb/Upload/Park/ad686063-0a10-4281-8382-7d0c6fa43290.pdf
- CY/T 170: http://www.fyxzz.cn/fileup/1004-5619/ITEM/20230403110345.pdf
- IEEEtran HOWTO: https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran_HOWTO.pdf
- IEEEtran.cls: https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran.cls
- Microsoft Q&A formula tabs: https://learn.microsoft.com/en-us/answers/questions/4798614/aligning-center-and-right-on-the-same-row
- Microsoft section break: https://support.microsoft.com/en-us/word/insert-delete-or-change-a-section-break
- PLOS Ten Simple Rules: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833
- UK AF charts: https://analysisfunction.civilservice.gov.uk/policy-store/data-visualisation-charts
- JSCB 参考文献: https://publish.cnki.net/journal/portal/jscb/client/news/jscb_7ae53500-d4db-47fb-885c-7e479fb49b25
- SSTX 参考文献: https://scan.cbpt.cnki.net/portal/journal/portal/client/news/8bc3aeefa49904e08f60ec8b21aa11f6
- Cornell IEEE refs: https://chec.engineering.cornell.edu/ieee-reference-page-entries/
- Elsevier artwork sizing: https://www.elsevier.com/en-gb/about/policies-and-standards/author/artwork-and-media-instructions/artwork-sizing
- Elsevier AI policy: https://www.elsevier.com/connect/updated-generative-ai-policies-for-journals-supporting-responsible-use-while-protecting-trust
- Nature Geoscience editorial: https://www.nature.com/articles/s41561-024-01475-5
- Nature figure guide: http://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/ 、http://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/

---

## 9. 第二轮 CSDN 主题线索（提示词工程 / IEEE Word 模板 / matplotlib / LaTeX 中文 / WPS·Word / 查重与引用）

> 级别：均为**搜索摘要级**（CSDN 正文抓取多被 521 拦）；属教程/经验，**不是官方规范**。新线索已追加 `G_csdn.jsonl`（本轮后共 **137 条** = 第一轮 81 + 第二轮 56：30 条主题轮换 + 12 条补充 + 14 条续补），每条有 URL。

### 9.1 AI 论文写作提示词工程
- 《我的科研助理：提示词工程全方位指南》读书笔记二（https://xiaobaocode.blog.csdn.net/article/details/158571728）：**COA 框架**——Context（上下文/背景）、Objective（目标）、Audience（受众）；有效语境设置要说明「你需要什么具体帮助」（思路启发/写作润色/数据分析）；含 Google Scholar/PubMed 检索文献、初稿生成等提示词示例。
- 《我的 Codex 论文流程：15个skills、7个阶段、4个注意事项、1条红线》（https://grapecity.csdn.net/6a88440410ee7a33f29d8982.html）：用操作性定义/边界条件追问收窄研究问题；**输出 3 个可检验候选研究问题**（可研究对象、可能方法、需材料、最大风险）；草稿出来后固定搜「证明」「显著提升」「所有」三词检查夸大；「只要开始列章节，追问就停了」。
- 《研究生高效利器！Gemini 3.1 Pro 科研提示词工程手册》（https://blog.csdn.net/yuan2019035055/article/details/158935397）：分阶段提示工程——高级统计分析、内容创作与结构优化、表达精炼与风格调整、创新点提炼与贡献声明强化；审阅段落提升学术正式度、强化论证与量化贡献。
- **G 提醒**：此类文章属「CSDN 教程经验」；可用于提示词模板参考，不得写成期刊/学术规范。

### 9.2 IEEE Word 模板与样式
- 《科研小白必看：如何用Word搞定IEEE IOTJ论文格式？附最新模板下载链接》（https://blog.csdn.net/weixin_29199873/article/details/158673595）：**从官方渠道获取最新模板**，不要从别人论文里「扒」旧模板；Word 样式库 Title / Authors / Abstract / Heading 1 / Body Text 等。
- 《IEEE Access 投稿全流程指南：从模板下载到成功提交》（https://blog.csdn.net/moss5/article/details/151981548）：IEEE Access 主要提供 Word 模板；样式名 Title、Author、Affiliation、Abstract、Index Terms、Nomenclature、Main Text、Heading 1、Heading 2、Reference；一级标题用 Heading 1（如 `1. INTRODUCTION`）、二级用 Heading 2（`2.1. Proposed Method`）。
- 《IEEE Transactions 风格补充材料（Word）快速排版教程》（https://blog.csdn.net/BIT_HXZ/article/details/152556973）：**一键参数表（教程经验，非官方原文）** US Letter 页边距 上 0.75″、下 1.00″、左 0.625″、右 0.625″；表格行高设最小值（如 0.35–0.4cm）；表题/图表编号与常见问题修正。**必须注明是教程参数、以官方模板为准。**
- 《IEEE Word模板中参考文献编号不自动更新如何解决？》（https://ask.csdn.net/questions/9280719）：称模板默认禁用域代码自动更新、EndNote/Zotero 与 IEEE 样式的兼容性不足导致题注/交叉引用/序号未正确链接；建议启用域自动更新、规范引文管理器、全选 F9 刷新域（CSDN 经验）。
- 《EndNote文献编号如何自动添加中括号？》（https://ask.csdn.net/questions/8858327）：EndNote 输出样式可设置带中括号编号/上标，示例样式名 IEEE-[ ]-Superscript；Word 里可用「字体-上标」。
- 《论文排版之参考文献的自动生成、设置格式及引用》（https://blog.csdn.net/codepandacode/article/details/113730010）：知网/百度学术/IEEE 导出并格式化参考文献；中文/英文文献引用；通过替换把引用改为上标（格式→字体→上标）。

### 9.3 matplotlib 论文图导出规范
- 《Matplotlib科研级图表导出与样式标准化实战》（https://blog.csdn.net/u010030103/article/details/157578589）：科研图表导出看四维度——**文件格式、分辨率、尺寸、无多余元素**；模糊/锯齿优先导 PDF/SVG **矢量图**；不同刊/会议要求有差异，通用规范用于减少退回。
- 配合本汇总 §3 与 G_feedback_F：`pdf.fonttype=42`、`ps.fonttype=42`、`svg.fonttype='none'`；`pdffonts` 检查嵌入、PyMuPDF 检查文字可提取（未转曲）；白底无多余边框。

### 9.4 LaTeX 中文期刊模板
- 《Overleaf中文论文模板全攻略：从零配置到完美排版（附厦门大学模板实战）》（https://blog.csdn.net/jam55/article/details/152592134）：中文文档常用 ctexart / ctexrep / ctexbook；示例 `\documentclass[UTF8, a4paper]{ctexart}`；UTF8 编码；注意选编译引擎（中文通常需 XeLaTeX）。
- 《国内外期刊和学位论文等LaTeX模板编译报错如何解决》（https://blog.csdn.net/cmdos/article/details/154188467）：从期刊官网下载对应 LaTeX 模板，并按模板发布时间判断环境（老旧中文期刊模板可能需 CTEX 2.9，即旧版 CTeX 环境）；中文模板编译报错处理。
- **G 提醒**：模板与编译环境版本是投稿实务；「ctexart」是文档类、CTeX 2.9 是发行版环境，二者不要混写。

### 9.5 WPS / Word 排版技巧
- 《WPS常用操作---毕业论文格式修改》（https://blog.csdn.net/qq_44578108/article/details/144332183）：全文统一——中文宋体、西文 Times New Roman；把设置保存为样式复用；行间距/制表位等修改。
- 《如何设置WPS中论文页眉奇偶页不同？》（https://ask.csdn.net/questions/8807128）：页眉内容存储在**节的属性**而非页面级别；按节设置（分节）；可用样式引用/交叉引用自动提取章标题；学位论文页眉配置。
- 配合 §8.4：Word 分节+fēn栏、公式居中+右对齐制表位（MS Q&A）；本机 WPS/Word 渲染验证需 D/F 实测。

### 9.6 论文查重与引用规范
- 《英文论文查重显示重复，是怎么回事？》（https://blog.csdn.net/CrystalWhale/article/details/148405931）：引用语句未标注有风险；**正确引用也可能被系统标红（常见）**；用 APA/MLA/Chicago 等清晰引用后人工核对。
- 《4个实用降重技巧，亲测通过率提升80%》（https://blog.csdn.net/Jiangzikaoy/article/details/148241760）：标题含营销性数字「提升80%」，**非事实**；提到参考文献和公式可能被系统算重复、需规范引用格式、避免大段摘抄、提前清洗格式、排版影响查重——属 CSDN 经验。
- 《聪明的人已经用ai完成论文了！（含降重与提示词库）》（https://blog.csdn.net/qq_63720278/article/details/152073486）：降重应以保留学术真实与事实为前提；必要时直接引用并清晰标注来源；AI 改写只是第一步，人工润色与学术审阅是关键。
- **G 提醒**：查重/AIGC 检测的规则、阈值与是否把正确引用算重复，由学校/期刊/检测系统决定；**未取得权威条文**，不能把 CSDN 的「降重技巧/通过率」当规范。引用格式仍以 GB/T 7714 或 IEEE Reference Guide 为准。

### 9.7 第二轮并入 05 时的提示
1. 本轮新增内容以「CSDN 教程经验」标注，不要与 §7 的国标/IEEE 原文混同；例如 IEEE Word 页边距的 0.75/1.00/0.625/0.625 是 CSDN 教程参数，官方要求须查官方模板。
2. 「提示词工程」三篇可作为 E 的 prompt 设计参考；「查重与引用」三篇可作提醒，但不构成规范。
3. 与 §7/§8 冲突时，以 §7/§8 的原文（国标/行标/IEEE 手册/官方模板）优先。
4. 第二轮新增 JSONL 条目 56 条（原 81 → 137；含 12 条补充 + 14 条续补），已逐行校验合法（137/137）。补充批的 CSDN 条目多为文库/问答，权威性低、均标搜索摘要级。

### 9.8 补充批（20:00 前后，12 条；级别：搜索摘要级）
- **提示词工程**：
  - chenby186119/158571501《我的科研助理：ChatGPT全方位赋能科研新手指南》读书笔记一：语言润色提示词要求「更学术化/精炼、句式清晰多样、逻辑连贯」，加粗标修改、括号说明理由、指出表述不清/逻辑问题。
  - xiaobaocode/158573374《我的科研助理：ChatGPT全方位实用指南》读书笔记五：综述文献提示词模板速查；更精确用词示例（generate 替 produce、analyze 替 look at）；润色并要求若不合事实/逻辑则据原理修改。
  - weixin_44114030/160342186《麻省理工教授自用AI指令》：学术写作/润色/语法/降重指令集；摘要指令要求总结目标/方法/发现/意义并遵循领域指南——CSDN 观点，非学术规范。
- **Word/公式排版**：
  - ask/9072550《Mathtype如何设置公式右编号对齐》：区分行内/显示/带编号题注三种插入模式；称可用「样式+题注+制表位」实现。
  - qq_45019121/148090112《word（论文公式排版技巧）》：公式行前居中制表位、后右对齐制表位，公式与编号间按 Tab；与 G 的 §8.4 制表位法一致。
  - ask/9461715《Word公式居中但编号右对齐，如何实现且不破坏排版？》：原生 Word 对齐痛点；自定义制表位/VBA（SEQ Equation 域）方案。
  - qq_43369406/130595283《word_学习/本科(硕士)(博士)毕业论文》：Word365 中公式/图片/表格/参考文献；表格布局把公式居中、编号靠右；交叉引用生成参考文献。
- **模板/文献管理**：
  - wenku/3x80cn54bv《Elsevier期刊论文Word模板下载与使用指南》（CSDN 文库，低权威）：Elsevier 有单/双栏 Word 模板，先查目标刊要求、从官网下载。
  - weixin_44162814/151937161《Zotero + Word 插件管理参考文献的引用》：Zotero+Word 支持 IEEE 等样式自动编号更新；多文献场景省错。
  - ask/8784148《如何正确复制IEEE格式的文献引用？》：IEEE Xplore/Google Scholar 导出 BibTeX → Zotero/Mendeley/EndNote；Better BibTeX 键名优化；以 IEEE 官方样式为准。
  - wenku/2ukk773n5s《适用于中国学术期刊的LaTeX初学者模板》（文库，低权威）：LaTeX 排版/期刊格式/BibTeX/自定义宏包 Myformat.tex。
  - u013669912/162978988《LaTeX 学术排版 | 文档结构 / 段落参数 / 自定义命令》：摘要/关键词环境中英文、\abstractname 修改、enabstract 英文摘要环境。
- **查重与引用**：
  - wuwangzhiduoshao/169939663《计算机毕业论文格式规范与写作避坑》：正文引用 [1] 等参与计算；「降重是为规避机械重复，不是让查重系统失灵」；警惕网售降重服务；直接引用要引号+标出处+列参考文献。
  - m0_52376787/137459810《论文降重方法》：经典句上标尾注、改写句式等——CSDN 经验，部分做法不宜照搬（不得规避检测）。
  - 已有：CrystalWhale/148405931 英文查重（正确引用也可能被标红，按 APA/MLA/Chicago）、Jiangzikaoy/148241760 4 个降重技巧（含营销数字「80%」非事实）、weixin_32612263/169298417 查重率 vs AI 率（滑窗/哈希 vs 生成特征）。
- **G 提醒**：以上全部是 CSDN 教程/经验，**不是规范**；查重阈值/是否把正确引用算重复由学校/期刊/检测系统定；引用格式以 GB/T 7714 或 IEEE Reference Guide（本次未取到官方 PDF，见 §7.6 限制）为准。

### 9.9 续补批（20:10 前后，14 条；级别：搜索摘要级）
- **提示词工程/写作结构**：weixin_33308579/159150665（Qwen 摘要 prompt：背景/方法/结果/结论、第三人称、200-250 字——**与 GB/T 6447—2025 允许第一人称、400/300/150 字左右不一致，仅作 CSDN 示例**）；adg/696f45d4437a6b403369d7cf（腾讯元宝摘要 prompt：四要素、**「避免第一人称」与 6.1.3 冲突**）；fjiang/147578153（ACL 引言：问题→动机→方案→贡献；贡献三点式法则）；eastmount/121429729（英文引言四部分/贡献/句型）；qq_35082030/165244408（方法论文结构：标题/摘要/引言/相关工作/方法/实验/分析/结论；引言建立必要性）。
- **LaTeX/Word**：Lu_gl/145433597（IEEE 模板需 `IEEEtran.bst` 标准 BibTeX 样式）；qq_45913026/157141622（IEEEtran 相同作者题名破折号原因与做法）；m0_64236887/148084021（MathType 编号靠右可用隐藏框线表格）；m0_62263513/144544187（WPS 公式/题注交叉引用/右对齐）；weixin_34413326/151704467（LaTeX 摘要：abstract 中文/abstract* 英文由 babel/ctex 支持；titlepage 封面）。
- **科研绘图**：weixin_60784949/131320696（SCI 图：图内字体字号统一；Arial/Times；多数 SCI 6–12pt——经验）；weixin_30790841/98073919（MATLAB plot；称 Nature PDF/TIFF 600dpi、Arial 8–10pt——**与 G 核 Nature guide 5–7pt/主图矢量不符，不能当官方说法**）。
- **⚠️ 规避检测类（记录以警示，不建议采用）**：gitcode/6a0ee03f10ee7a33f2742ace（称用整段+引用降低 AIGC 判定）；weixin_68324476/147129334（称混格式/替换虚拟文献降低 AIGC 检测率）。→ 属规避检测/学术诚信风险，**不是规范，不可写进知识包作方法**；查重/AIGC 政策以学校/期刊为准。

---

## 10. 第二轮实测补充（G 审计所得，2026-12-14 19:55）

### 10.1 IEEE Access（重要：双栏，不是单栏）
- 来源：D 的 `D_journal_profiles.json`（144-PDF 快照，19:33:18）与 `specs/format_presets.json`（19:40）实测；G 复核 JSON。**37 篇 IEEE Access PDF 全部为 2-col（双栏）**，与「Access 为单栏版式」的误说相反。
- 实测参数（37 篇，含页眉页脚口径）：页面约 **576×782.93pt**（≈203.2×276.2mm）；页边距 左36.2/右37.7/上31.2/下31.5pt；**栏间距 19.7pt**；**栏宽≈241.2pt（8.51cm）**、版心宽≈502.1pt（17.71cm）；正文 9.96pt / 行距 12pt（1.20×）；题名 21.92pt 左对齐；摘要 9.96pt、`ABSTRACT` 全大写同段；首页题名/摘要通栏、正文双栏。**Access 官方 Word/LaTeX 模板 G 未取到（Cloudflare 403）；以上是语料实测而非官方模板规定**；Access 的摘要/题名等按 IEEE 通用规范，专有规定未逐条核对。
- 用途：`paper_figure.py` 的 `ieee-access` 预设不能用 IEEEtran 的 8.89/18.2cm；建议单栏≈8.51cm、双栏≈17.71cm（或按 --width-cm 覆盖）；D 的 format_presets 已正确列为双栏；F 的 docstring 曾写「单栏版式」已告其改。

### 10.2 本机开源/备用字体（实测存在）
- TeX Live 2026（kpsewhich 实测）：`FandolSong-Regular.otf`、`FandolHei-Regular.otf`、`texgyretermes-regular.otf`（Times 兼容）。路径在 `D:\texlive\2026\texmf-dist\fonts\opentype/public/...`。
- Windows `C:\Windows\Fonts`（只读列目录）：simsun.ttc、simhei.ttf、times/arial、msyh、**NotoSerifSC-VF.ttf、NotoSansSC-VF.ttf**；未见 SourceHanSerif-Regular.otf。
- 建议：投稿按目标刊字体（宋体/黑体/Times/Arial 等）；跨机/CI fallback：宋体→FandolSong→Noto Serif SC，黑体→FandolHei→Noto Sans SC，Times→TeX Gyre Termes/Liberation Serif，Arial→Liberation Sans；meta 记 font_fallback；许可：未找到 SimSun/Times New Roman 通用嵌入许可结论，按刊/字体许可确认（非法律意见）。

### 10.3 IEEEtran.cls 本地可用（不系统安装）
- `G_src\IEEEtran.cls`（CTAN 原版 v1.8b，281,957 B）。G 在临时目录用 `\documentclass[journal]{IEEEtran}` 编译成功（pdflatex exit 0，1 页 24,666 B）；系统 `kpsewhich IEEEtran.cls` 无结果（未系统安装）。→ D 的 paper-ieee.tex 用 article+geometry 作可移植回退可以保留；若要官方样式，把 IEEEtran.cls 放到编译目录或本地 texmf 即可。官方类的默认页边距/标题字号与 D 实测参数不同，投稿以官方类默认值为准。

### 10.4 第二轮产物审计要点（详见 G_audit 第二轮节）
- `writing_rules.json` v1.4：44 条规则（must 10 全为规范条款，should 24，may 10），round2_recheck 已填 153 PDF/28 zh/125 en、118 唯一英文题名、clean 摘要 n=103，GB/T 6447—2025 条款已更新；G 另确认 6.1.2「摘要」2 字、7.7、7.8、7.9、7.10–7.12 等正式版全文。
- `figure_rules.json`：修掉未转义引号后合法；104 规则（规范54/经验21/实测29），均有 basis；145 快照（1386 唯一图/188 中文+1302 英文图题/1143 raster）。与 F_figures.md 的 107 快照需同步（G 已告 F）。
- `format_presets.json`：JSON 合法，3 预设（zh-journal/ieee-tran/ieee-access）、129 个 value+status+evidence 参数叶（D 称 130，待对）；每叶有证据；status 实测59/规范59/未验证11；问题：zh-journal 下边距与 paper-zh 差 3.5pt、附录B 资料性应改「规范参考」等（已告 D）。
- `paper_figure.py`：G 用 box/line/bar/scatter 四类实测 exit 0，PDF 尺寸精确、字体嵌 emb=yes、meta 有 source_csv+sha256；box 的 tick_labels 回退修复通过。


