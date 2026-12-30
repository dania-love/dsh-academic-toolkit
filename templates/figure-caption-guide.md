# 论文图题模板与 13 类配图 Checklist（figure-caption-guide）


> **路径迁移说明（2026-12-24）**：本文中出现的 `E:\academic-corpus\...` 多为实验期间的历史路径。主人 2026-12-24 确认：E 盘该目录只删除 `_scratch`、`_work`、`pdf`、`安装的东西` 四个子目录；`论文材料PDF版`、`论文材料Word版`（各 995 篇）保留作后续训练语料，`通用学术插件包` 备份镜像保留。因此文中指向 `_work/...`、`安装的东西/...`、`pdf/...` 的路径删除后不再可用（对应材料已迁到 D，见下），指向 `论文材料PDF版`/`论文材料Word版` 的路径仍有效。D 盘全局位置：**`D:\dsh-local\data\academic\`**（proficiency 数据集/交付/deliverables/geom26/best168/FINAL、learn 学习源、probe_smoke、corpus-meta）、**`D:\dsh-local\tools\pylibs`**（PyMuPDF 等 Python 库）、**`D:\dsh-local\tools\academic\`**（drawio/inkscape/graphviz/texmf）。查实验数字可看包内 `knowledge/09` 或 `D:\dsh-local\data\academic\proficiency\FINAL-熟练度实验收口.md`。


> 版本：v1.0 · 2026-12-14 · 作者：agent-f（F）
> 依据：`通用学术插件包/specs/figure_rules.json`（机读规则，104 条，每条带 evidence_type=实测/规范/经验）、`_work/learn/F_figures.md`（语料学习报告）、`_work/learn/G_feedback_F.md`（外部官方核查）。
> 语料快照：145 篇 PDF（140 篇有编号图题，1386 个唯一图）、26 篇 docx；统计脚本在 `_work/learn/F_tmp/`。
> **使用原则**：目标期刊的 Author Guidelines 永远优先；本指南的「规范」来自 CY/T 171—2019、GB/T 7713.2—2022、IEEE Style Manual、Nature figure guide、PLOS TSRS、UK AF 等；「实测」是语料统计；「经验」是本机/Origin 风格默认，可按刊覆盖。**不要照抄语料里的错误习惯**（如把 `图2 数字技术普及度` 当表格而非表格化条形图）。

---

## 一、图题模板

### 1.1 中文图题模板（规范 + 实测）

**基本格式（实测：`图N` 106 条 + `图 N` 82 条，n=188；中位 19 字）**
```
图N  <对象>的<类型>
```
- 图号与图题之间留一字空/1 个空格（CY/T 171—2019 7.2.1.2；GB/T 7713.2—2022 5.4.3）。
- **不在图题末尾加句号**（语料 0/188 条以 `。` 结尾）；编号后不加 `.` 或 `:`。
- 图题置于图的正下方居中（CY/T 171 7.2.1.1；GB/T 7713.2 5.4.3）。
- 图题字号宜小于正文（CY/T 171 7.2.1.4；实测图注中位 8.0pt vs 正文 10.0pt，比值 0.80，n=140 篇）。

| 场景 | 模板 | 语料/规范示例 |
| --- | --- | --- |
| 结构/框架/流程 | `图N <系统/方法/模块>的<结构图/框架/流程图>` | 图1 控制系统结构图（PID）；图 1.1 基于代理模型的全局敏感性分析的流程（SA）；图3 融合颜色恢复的内镜图像超分辨率重建框架（Endo） |
| 曲线/仿真结果 | `图N <条件>下<对象>的<响应/变化/对比>` | 图3 解耦之前滚转通道对侧向输入的阶跃响应（PID）；图3 标称模型仿真结果（MPC）；图4 增益失配仿真结果（MPC）；图4 严重增益失配仿真结果（MPC） |
| 数据对比/统计图 | `图N 各类<对象>在不同<变量>下的平均<指标>`（可加样本量） | 图 2.5 各类代理模型在不同耦合程度下的平均 RMAE (N : 样本个数)（SA）；图 3.5 测试函数 2的全局敏感性分析结果 (N : 样本个数)（SA） |
| 分图（多面板） | `图N <总述>。(a)<说明>; (b)<说明>; (c)<说明>`（分号分隔，图内只留 a/b/c） | 图1 内镜图像多通道可视化对比。(a)真值图像; (b)B 通道图像; (c)G 通道图像; (d)R 通道图像; (e)L 通道图像（Endo） |
| 影像/实验效果 | `图N 各方法在<数据集>上的<视觉效果/重建结果>` | 图8 各方法在定量测试集上的视觉效果（Endo）；图 5 两组学生问答的认知网络分析结果（Edu） |
| 统计/误差说明（放图题） | `图N <对象>…（n=<每组精确样本量>，误差棒=<SD/SEM>）` | 规范（Nature 报告要求）；语料：图4 HRDRL-Net 在5次独立训练中的平均奖励值和标准差（HRDRL 图4） |
| 表题（表上，不在图下） | `表N <对象><类型>` | 表1 变量定义和描述性统计（Digital）；表 1 关系模型与控制模型计算复杂度对比（MPC） |
| 双语（仅目标刊要求时） | 中文一行 `图N <标题>`，下一行 `Fig.N <English title>`（同号、语义对应） | 图1 基于大模型的具身智能工作概览 / Fig. 1 Overview of embodied intelligence work based on large models（Embodied） |

**中文图题写作细则**
- 名词短语为主，不写完整句子末尾加句号；图题只说明「图是什么」，结果解读放正文（Nature 要求图注不重复 results/methods）。
- 括号里放单位/样本量/印刷说明：`(N : 样本个数)`、`(单位 : mm)`、`(电子版为彩图)`（语料实例）。
- 整图注放图题下方（如 `注：…`），图元注（符号解释）在图题上方（CY/T 171 7.2.2；语料 Digital 图2 的「注：…不可相互比较」）。
- 中文图题长度中位 19 字、p75 26 字；>50 字一般只出现在多面板长解释（如 Endo 图1 68 字）——能短则短。

### 1.2 英文图题模板（IEEE / Nature，规范 + 实测）

**IEEE 模板（IEEE Style Manual p14–15；实测英文前缀 `Fig. N.` 879、`Fig.N.` 49、`FIGURE N.` 372、`Figure N.` 2）**
```
Fig. N. <Title sentence>.
```
- `Fig.` + 编号 + **句点** + em space + 题文；**首词大写**；**不以 A/An/The 开头**；句首也用缩写 `Fig.`；句末句点（语料 87.9% 以句点结尾）。
- 多面板：`Fig. N. <总标题>. (a) <说明>; (b) <说明>.`；正文引用 `Fig. 1(a)`。
- 表：`TABLE I`（罗马数字）居中表上方，题末一般不加句号；例 `TABLE I` / `PARAMETER VALUES`。
- 复用 IEEE 图需向 IEEE Xplore 许可并在 caption 末加被引文献编号；复现他图可用 `(image from [n])`（语料 ViT 图2/3/5/8）。

| 场景 | 模板 | 语料/规范示例 |
| --- | --- | --- |
| 方法架构 | `Fig. N. An illustration of the <Method> architecture. <1–2 句补充说明>.` | Fig. 2. An illustration of the SegNet architecture. There are no fully connected layers and hence it is only convolutional…（SegNet Fig.2） |
| 框架/总览 | `Fig. N. General framework of <task/system>.` | Fig. 6. General roadmap of unifying KGs and LLMs.（Unify Fig.6） |
| 结果曲线 | `Fig. N. <Metric> of <method(s)> on <dataset/condition>.` | Fig. 4. Recall versus IoU overlap ratio on the PASCAL VOC 2007 test set.（Faster R-CNN Fig.4） |
| 统计/重复实验 | `Fig. N. <Measure> of <method> over <n> independent <runs/trials>; error bars indicate <SD/SEM>.` | Fig. 4. Average rewards and standard deviations of HRDRL-Net over five independent training runs.（HRDRL 图4） |
| 分图/多面板 | `Fig. N. <总标题>. (a) <说明>; (b) <说明>; (c) <说明>.` | Fig. 1. Different schemes for addressing multiple scales and sizes. (a) Pyramids of images… (b) Pyramids of filters… (c) We use pyramids of reference boxes…（Faster R-CNN Fig.1） |
| 箱线图/分布 | 图题必须解释 box/whisker/median：`Boxes range between the 25th and 75th percentiles…` | Fig. 3. Test set performance for all 200 trials (top) and for the best 10% (bottom)… boxes range between the 25th and 75th percentiles…（LSTM Fig.3） |
| 来源/复现 | 题末或括号内标注来源 | Fig. 5. The framework of ViT (image from [15]).（ViT 图5） |
| Nature 风格（若投 Nature 系列） | `Fig. N. <brief title sentence>. <描述性说明，不重复 results/methods>`；图注 250 词以内（另有文档说 ≤100 词，按目标刊最新指南） | 规范（Nature brief guide；G §9/§17） |

**英文图题长度实测**：中位 96 字符（p25 56、p75 219、max 697；n=1302）；短题如 "Fig. 5. Example of sentiment classification prompt."（51 字符），长题是 LSTM/BRATS 的多句统计/实验说明——**不设统一字数硬上限、不截断**（IEEE 未规定字数上限；Nature 有 <250 words / ≤100 words 两种文档说法，按目标刊最新指南；检查器可配置 caption_max_words 仅警告）。

### 1.3 图题必须包含的 6 个要素（一张 checklist）
- [ ] ① 编号 + 简洁题名（中文 `图N 标题`；英文 `Fig. N. Title.`）。
- [ ] ② 图是什么/对象与条件（方法名、数据集、条件；不复述正文结果）。
- [ ] ③ 多面板说明 `(a)(b)(c)`（图内只有字母/短标签，说明在图题）。
- [ ] ④ 统计信息：每组精确 n、误差棒定义（SD/SEM/CI）、中心量（mean/median）；箱线图定义箱/须/中位/分位；**n<3 不写统计/误差棒**；n≤5 建议画个体点（Nature 报告规范）。
- [ ] ⑤ 来源与许可：自绘可不标/按刊；借图 `Reprinted/Adapted with permission from [ref]`（非 CC/OA 需许可；CC BY 需署名+许可+是否改动）；只在 caption 写 `[n]` 不能代替许可；AI 辅助示意图按刊披露（Elsevier 允许解释性图但须披露；Springer Nature/Nature Geoscience 默认不允许生成式图像）。
- [ ] ⑥ 符号/缩写/单位：图注中未定义又需理解的符号、缩写、单位要说明；图内与正文/公式术语一致。

### 1.4 中英差异速查
| 项 | 中文 | 英文 |
| --- | --- | --- |
| 编号格式 | `图N` 或 `图 N`（一字空）；无编号后标点 | `Fig. N.`（IEEE；句点+em space）；`FIGURE N.`（IEEE Access 风格）；`Figure N.` 少 |
| 结尾标点 | 不用句号（实测 0%） | 用句点（实测 87.9%） |
| 长度 | 中位 19 字；短 | 中位 96 字符；可多句（分图/统计/来源） |
| 分图 | `(a)…; (b)…` | `(a) …; (b) …`；正文 `Fig. 1(a)` |
| 表题 | `表N 标题`，表上 | `TABLE I`（罗马数字）居中表上，题末不加句号 |
| 双语 | 仅目标刊要求时（语料 10 篇中文刊双语，80 对） | 英文刊无中文图题 |

---

## 二、13 类图配图 Checklist（每类：必查 + 模板 + 实例 + 常见坑）

> 依据：`figure_rules.json` 的 `figure_types_13` + checklist；实例页码为论文 PDF 页（详见 `F_figures.md` §2.2）。
> 自动路由提示（G #24）：人工 checklist 可保留 13 类；自动路由建议「13 主类 + 关键词映射 + 允许多标签 + 低置信度兜底问人」，「其他」类拆为 ui_screenshot / pie_ring / 3d_surface / network；关键词表见 `figure_rules.json` 的 `figure_routing`（先自验边界样本：架构vs网络、热图vs3D、UI截图vs示意、in-cell vs 柱）。

### 1) 架构图 / 框架图 / 模型结构图
- [ ] 输入→主干→输出流向清楚；模块按正文算法/方法顺序排列。
- [ ] 模块名、缩写、层名、张量/通道维度与正文/公式完全一致（如 `conv layers`、`feature maps`、`RPN`、`RoI pooling`、`classifier`）。
- [ ] 操作/颜色/线型有图例或图内说明（如 Conv+BN+ReLU、Pooling、Upsampling、Softmax 各一色）。
- [ ] 箭头指向唯一、不穿框；线条/文字不重叠；缩到版心字号可读；矢量 PDF/EPS/SVG（主图不要 PNG 截图）。
- [ ] 复现他人图：`(image from [n])`/许可说明；改编用 `Adapted from [n]`。
- 模板：`图N <方法>的整体框架` / `Fig. N. General framework of <method>.`
- 实例：SegNet Fig.2（操作图例）；Faster R-CNN Fig.2（RPN 统一网络）；Endo 图3–7；PEFT 图4–7；Embodied 图3；Power 图3–6；CT 图1–2；ViT 图5/图8。
- 常见坑：自造模块名；维度/层数写错；颜色无图例；把架构图画成位图；复现他图漏来源/许可。

### 2) 流程图 / 原理流程图
- [ ] 开始/结束、步骤、判定分支、回环完整；每框一个动作（动词短语）；分支条件写在箭头/框内。
- [ ] 先后顺序与正文算法/方法步骤一一对应；数值/阈值与正文一致。
- [ ] 箭头正交或清晰折线，不交叉穿框；黑白也可辨；文字不溢出框。
- 模板：`图N <方法>的流程` / `Fig. N. Generic flow diagram of <method>.`
- 实例：SA 图1.1（代理模型全局敏感性分析流程）；BRATS Fig.11；Endo 图4；CT 图1；Edu 图4；Unify Fig.6。
- 常见坑：判定无条件；步骤缺输入/输出；框内文字过多；与正文顺序不一致。

### 3) 分类树 / 分类图 / 路线图
- [ ] 层级（根→类→子类→方法/模型）与正文节标题一致；无遗漏/错挂。
- [ ] 节点中的方法名/缩写拼写正确；引用 `[n]` 可核（真实文献）。
- [ ] 宽图考虑跨栏（宽 > 版心 1/2 宜通栏）；框/线不重叠；浅色分组有语义。
- 模板：`图N <领域>方法分类` / `Fig. N. A taxonomy of <field>.`
- 实例：PEFT 图1；Embodied 图1；STGCN 图1；PLMKG 图1；Unify Fig.7/8；CNNs 图4；OD20 Fig.2。
- 常见坑：分类名自创；层级与正文目录不符；字号过小（跨栏后仍须可读）。

### 4) 时间线 / 历程图
- [ ] 年份/事件按时间顺序、无错位；年份可核对（正文/文献）。
- [ ] 多泳道/分层（如 Embedding/Encoder/Decoder）明确；符号图例（实心=开源、空心=闭源）写清。
- [ ] 用颜色标注本文关注类（如 ViT 图1 红字标 vision transformer）必须在图注/图例解释。
- 模板：`图N <领域>发展历程` / `Fig. N. Key milestones in the development of <field>.`
- 实例：Chat2VIS Fig.1；Unify Fig.2；PEFT 图2；ViT 图1；OD20 Fig.2、Fig.5–8。
- 常见坑：年份/模型名错误；节点过密重叠；不解释符号。

### 5) 结果曲线图（含误差带/双轴）
- [ ] x/y 轴有名字与单位（`量/单位` 或 `量 (单位)`）；刻度等距（等距规则：像素距离相同 ±1px）；对数轴只用 10^n 主刻度并关次刻度（或按本机规则用断轴）。
- [ ] 多序列有图例（颜色+线型/标记）；同一变量全文同色；灰度打印可辨；颜色色盲友好（Okabe-Ito；避免红绿/rainbow）。
- [ ] 多次测量/统计 → 误差棒/阴影带 + 图注定义 SD/SEM/CI 与 n；单次确定性仿真不造误差棒并在图注写「仿真/单次」。
- [ ] 子面板 (a)(b)(c) 标签与图注一致；双 y 轴非默认（确需时写清两轴含义/单位或分面板）。
- [ ] 数据来自真实实验结果/CSV，与表格/正文数值一致；不可用扩散模型"画"数据。
- 模板：`图N <条件>下<对象>的<指标/响应>随<自变量>的变化（n=…，误差棒=标准差）` / `Fig. N. <Metric> of <method> on <dataset> as a function of <x>.`
- 实例：PID 图3/4；MPC 图3–5；CT 图4（5 次独立训练 mean±std）；LSTM Fig.4；Faster R-CNN Fig.4；ViT Fig.6；LeNet Fig.5/6；BRATS Fig.1；OD20 Fig.3。
- 常见坑：轴无单位；多序列无图例；yn 写错；把确定性仿真加假误差棒；双 y 轴误读；rainbow/红绿。

### 6) 柱状图 / 条形图 / 表格化条形图
- [ ] y 轴从 0 起；组内/组间留白足够；数值标注不压条、不切边（缩到版心检查）。
- [ ] 多方法用颜色/纹理/图例区分（灰度可辨）；统计柱带误差棒且图注定义 SD/SEM/n。
- [ ] 类别顺序固定（按数值/正文顺序），长类别名可横向条形或旋转标签，不挤叠。
- [ ] 表格化条形图（in-cell bar）**默认禁用**；仅当目的为「列内趋势」、每列归一化基准写明、格内给数字、图注明示不可跨列比较、不作关键结论唯一呈现时才允许（Digital 图2 属有注例外）；否则用共同尺度/小倍数/普通柱图（G #21；figure_rules.json chart.in_cell_bar）。
- 模板：`图N <方法/对象>在<条件/数据集>上的<指标>比较（n=…，误差棒=…）` / `Fig. N. Comparison of <methods> in terms of <metric>.`
- 实例：Digital 图1/图2；SA 图3.2/3.5；Chat2VIS Fig.5–10。
- 常见坑：截断 y 轴；3D 柱；不给不可比说明的标准化条；条间塞文字；误差棒无定义。

### 7) 散点图
- [ ] x/y 指标与单位清楚；分组用不同 marker/颜色并在图例或图注说明。
- [ ] 拟合线/相关系数/R² 若有必须基于真实数据并写清；样本量 N 可标。
- [ ] 点过多时降低点透明/尺寸或分面板；标注不重叠。
- 模板：`图N <对象>的<变量A>与<变量B>关系（散点）` / `Fig. N. Relationship between <A> and <B> for <samples>.`
- 实例：SA 图2.2（采样分布）；SA 图4.8；CNNs 图5（标注 4 groups/no/2/1 group）；Chat2VIS Fig.5/6。
- 常见坑：过度拟合线；无分组说明；把散点当柱状图用。

### 8) 箱线图 / 分布图
- [ ] 图注定义：箱（25th–75th 或 IQR）、须线（如 5th–95th 或 1.5×IQR）、中位线、离群点；否则看不懂。
- [ ] 每组 n 写图注；n≤5 建议画个体点；n<3 不画统计量。
- [ ] 多面板/多数据集标题清楚（如 TIMIT / IAM Online / JSB Chorales；弱耦合/强耦合；小样本/大样本；无噪声/有噪声）。
- 模板：`图N 不同<条件/模型>的<指标>分布（n=…；箱=…，须=…，中线=中位数）` / `Fig. N. Distribution of <metric> across <groups> (n = …; boxes show …, whiskers …, line …, centre …).`
- 实例：LSTM Fig.3（200 trials，boxes 25th–75th，red median，grey background）；SA 图2.4–2.9（水平箱线，RAAE/RMAE）。
- 常见坑：不定义须线；用均值柱代替分布；不同 n 的组并列不说明。

### 9) 热力图 / 云图 / 色标影像
- [ ] colorbar 带刻度与量纲/单位；色标按数据类型选 sequential/diverging（避免 jet/rainbow）。
- [ ] 色盲友好、灰度打印可辨（必要时加等值线/标注）；色标范围一致（多面板同尺度或说明）。
- [ ] 原始影像/显微/CT/MRI 不得生成或修改（AI 禁用，见规范）；样本/slice/层厚等上下文写清；显微/照片加比例尺（可编辑，不压平）。
- 模板：`图N <对象>的<物理量>分布云图（单位：…）` / `Fig. N. <Quantity> maps of <samples> (scale bar = …; colour bar in <unit>).`
- 实例：CT Fig.3/Fig.6（colorbar 0–1）；BRATS Fig.2/3/10；SA 图4.6（固化变形云图）；CNNs 图2/3（卷积核网格）。
- 常见坑：无 colorbar/单位；rainbow；多面板色标不一致；AI 篡改影像。

### 10) 示例图 / 示意插图
- [ ] 概念关系准确，术语与正文一致；非数据图不画假数据/假坐标。
- [ ] 引用/改编他人图：标来源与许可；AI 辅助示意图按目标刊政策披露（Elsevier 允许解释性图并披露；Springer Nature/Nature Geoscience 默认不允许生成式图像）。
- [ ] 颜色有语义（如蓝=…、绿=…）并在图注/图例说明；文本框/图标不遮挡。
- 模板：`图N <概念/示例>示意` / `Fig. N. Illustration of <concept>.` / `Fig. N. Example of <task/prompt>.`
- 实例：Unify Fig.1/4/5；Embodied 图2/4；PLMKG 图2/3；Edu 图1/2；BRATS Fig.4；LSTM Fig.1；MTL Fig.1–3；SA 图4.1/4.5。
- 常见坑：示意与正文流程不一致；自造术语；把概念图当定量图；漏 AI 披露。

### 11) 照片 / 影像 / 实验结果图
- [ ] 每行/每列标清（方法名/样本/条件）；子图标 `(a)(b)(c)` 与图注对应。
- [ ] 对比实验同条件（同一输入/测试集）；数据集与测试集名写清（如 CamVid day and dusk、SUN RGB-D、PASCAL VOC 2007、MS COCO test-dev、Mayo test set）。
- [ ] 分辨率：照片 ≥300 dpi（Nature 导出≥450）；主图尽量矢量拼版、保留可编辑文字/比例尺；不过度压缩。
- [ ] 真实影像不得 AI 生成/修改；可加框/掩膜/色条但不得改变原始数据内容。
- 模板：`图N 各方法在<数据集>上的<视觉/重建>效果对比` / `Fig. N. Qualitative comparison of <methods> on <dataset>.`
- 实例：SegNet Fig.1/4；Faster R-CNN Fig.3/5/6；Endo 图1/8–10；BRATS Fig.2/3/10；LeNet Fig.3/4/7/8；Embodied 图2/4；Power 图7。
- 常见坑：无行列标签；不同条件对比；低清/截图；漏来源/许可；AI 改图。

### 12) 表格（三线表）
- [ ] 表题在表上方居中（`表N …`）；表注（符号/显著性/缩写定义）在表下；与图题区分。
- [ ] 三线表（顶线/表头线/底线，少竖线）；数字小数位一致；单位放表头；显著性星号与检验说明齐全。
- [ ] 表格编号独立（表1/Table I）；IEEE 用罗马数字 TABLE I，题末一般不加句号；正文引用同号。
- 模板：`表N <对象/变量>的<定义/结果/对比>` / `TABLE I <TITLE>`（表上）。
- 实例：Digital 表1–4；MPC 表1；Faster R-CNN/SPP 多张 TABLE；基于大语言模型的智能问答系统研究综述 26 个表题。
- 常见坑：表题放下方；竖线过多；小数不一致；表注缺定义；表与图重复表达同一数据。

### 13) 其他（截图 / 代码提示词 / 饼图 / 网络图 / 3D；自动路由时拆为 ui_screenshot / pie_ring / 3d_surface / network）
- [ ] **截图**：正式投稿不推荐直接截图；重绘为矢量或高分辨率图，界面截图需说明软件/版本/获取日期。
- [ ] **代码/提示词**：等宽字体、行号可省、代码可核；提示词原文用引号并注明来源/模型版本（Chat2VIS Fig.4）。
- [ ] **饼图**：不用于比较数量；分类 ≤5、标总数/百分比；优先堆叠柱/点图（PLOS TSRS Rule 7）。
- [ ] **网络图**：节点/边/权重图例、布局可重复（固定随机种子）、节点标签不重叠（Edu 图5、STGCN 图6、MTL Fig.2）。
- [ ] **3D 曲面/有限元**：真实模型/仿真数据；三轴名+单位；视角一致；色标带单位；说明仿真软件/边界条件（SA 图3.6/3.7、图4.4）。
- 模板：`图N <对象>的<3D 曲面/网络结构/界面>示意` / `Fig. N. <3D surface/network/UI> of <object>.`
- 常见坑：低清截图当主图；饼图比较数量；网络图无图例；3D 无轴/单位。

---

## 三、通用自查（配图前 + 投稿前）

**配图前**
```
□ 图型与数据关系匹配（趋势→折线；比较→柱/条；分布→箱线/直方/散点；关系→散点；构成→堆叠柱；不确定→误差棒；矩阵→热图；结构/流程→矢量示意）
□ 数据来源是真实实验/CSV；没有的列不画（不编数据、不编误差棒、不编 n）
□ 目标刊：栏宽/字号/字体/分辨率/AI 政策/图注格式已查（venue 预设只是本地默认）
```
**图内/图注**
```
□ 轴名 + 单位；刻度等距；对数规则正确；无上/右边框可选、默认无网格
□ 多序列图例/线型/标记齐全；颜色色盲友好且灰度可辨；无水印/装饰/彩色文字
□ 有统计 → n + 误差棒定义（SD/SEM/CI）+ 中心量；箱线图定义箱/须/中位/分位；单次仿真写明
□ 面板 (a)(b)(c) 与图注/正文一致；术语/缩写/符号与正文一致
□ 图题在图下（表题在表上）、编号连续、正文有引用、顺序正确
□ 借图/改编有许可与来源；AI 示意图按刊披露；原始影像无 AI 修改
□ 图内字号按最终印刷尺寸（Nature 5–7pt；IEEE 8pt；中文常见≥6号≈7.5pt 按刊）
□ 字体：按目标刊用字体（中文宋体/黑体，英文 Times/Arial/Helvetica）；缺字体按 fallback（FandolSong/Noto Serif SC；TeX Gyre Termes/Liberation Serif）并在 meta 记 font_fallback；SimSun/Times 跨机/许可按刊确认
□ 导出：主图矢量 PDF/EPS/SVG，字体嵌入（Type42）、不转曲；`--formats pdf,png,eps,svg,tif`（默认 pdf,png）；PNG/TIFF 默认 300dpi（IEEE 线图/含表可 600dpi）；PNG300 只作预览，不承诺满足所有刊
□ 原始数据 CSV + 绘图脚本 + 图同目录归档（本任务自设规范；期刊按 Data/Code Availability 声明）；来源声明写入 meta.source（source_type/license_ref/permission_ref/original_ref/ai_disclosure/asserted_by；作者声明非机器验证）
```

**不可出现（红线）**
- 编造/篡改数据、误差棒、n、显著性；AI 生成/修改数据图与原始研究影像；
- 只用 `[n]` 不获许可复用他人图；自造方法名/单位；图与正文/表格矛盾；
- rainbow/jet、红绿同用、彩色文字、背景格线（Nature 指南）；3D 柱/饼图比大小、柱图截断 y 轴；
- 文字重叠/切边/缩到版心不可读；低清截图当主图；把仿 Origin 版式说成 Origin 导出。

---

## 四、配套文件
- 机读规则：`D:\dsh-local\skills\通用学术插件包\specs\figure_rules.json`（**109 条**，每条含 evidence_type（实测/规范/经验）+ basis；规范类另有 authority_kind（standard/guideline/policy/mixed）区分标准与权威指南；含 `figure_routing`（13 类关键词+多标签+兜底）与 `script_contract`；与 `paper_figure.py` 对应）
- 绘图脚本：`D:\dsh-local\skills\通用学术插件包\scripts\paper_figure.py`（line/bar/scatter/box；`--venue zh-journal|ieee-tran|ieee-access|none`，ieee-access 为**双栏** 8.51/17.71cm；`--layout single|double`；`--formats pdf,png,eps,svg,tif`；误差列 `_sd/_sem/_ci95/_err` 对称半宽 + `_errlo/_errhi` 非对称误差量；字体 fallback+meta 溯源；`--source-type/--license-ref/--permission-ref/--original-ref/--ai-disclosure/--asserted-by`；meta 含 source_csv+sha256、实测 PDF 页面尺寸、font_fallback、source 等）
- 示例产物：`E:\academic-corpus\_work\learn\F_tmp\fig_examples\fig_line_zh.{pdf,png,csv,meta.json}`、`fig_bar_en.*`、`fig_scatter_en.*`、`fig_box_zh.*`、`gtest_box.*`、`fig_scatter_access.*`（Access 双栏）、`fig_asym_en.*`（非对称误差）、`fig_formats_test.*`（pdf/png/eps/svg/tif）、`fig_fallback_test.*`（字体 fallback）、`fig_adapted_test.*`（来源声明）
- 学习报告与证据：`E:\academic-corpus\_work\learn\F_figures.md`（§0–§9 已同步 145 主快照；§11/§12 历史记录）、`G_feedback_F.md`（第一轮 16 条 + 第二轮回传）、`G_research.md`；语料统计 `_work\learn\F_tmp\*.json`

---

## 五、修订记录（第二轮 G/lead 回改，2026-12-14）
- **IEEE Access 更正为双栏**（D 实测 37 篇 Access：页 576×782.93pt、栏距 19.7pt、栏宽 241.2pt≈8.51cm、版心 17.71cm、正文 9.96pt；官方模板未取到）；脚本/spec/本指南的 venue 说明同步。
- **图注字数**：不设统一硬上限、不截断；Nature <250 words / ≤100 words 两版按目标刊；检查器可配置 caption_max_words 仅警告。
- **非对称误差**：新增 `_errlo/_errhi`（相对 y 的误差量、非绝对界；yerr=[lo,hi]）；只给一侧警告跳过；同时存在优先非对称并警告；meta 记 error_mode。
- **字体 fallback**：中文 SimSun→FandolSong→Noto Serif SC→…；英文 Times New Roman→TeX Gyre Termes→Liberation Serif→…；meta 记 font_fallback/fallback_from；开源发布优先 Fandol/Noto/TeX Gyre/Liberation。
- **in-cell 标准化条形图**：改为「默认禁用 + 有注例外」（列内趋势、写明归一化基准、格内数字、图注不可跨列比较、非关键结论唯一呈现）。
- **格式/分辨率**：`--formats` 支持 pdf/png/eps/svg/tif；主图 PDF 矢量优先，PNG300 仅预览，IEEE 线图 raster 600dpi。
- **许可/AI 字段**：meta.source 可选字段；adapted/reprinted 缺许可仅警告；ai_assisted/ai_generated 数据图拒绝；作者声明非机器验证。
- **13 类路由**：自动路由加关键词+多标签+兜底；「其他」拆 ui_screenshot/pie_ring/3d_surface/network；边界样本先自验。
- **F_figures.md 同步 145 主快照**（188 中/1302 英图题、1386 唯一图、1143 raster、跨栏 31.0%、跨栏宽 0.817/单栏 0.401、93.5% 正文引用）；旧 107 快照仅历史。
- **evidence 分类**：规范类加 authority_kind（standard/guideline/policy/mixed）；GB/T 7713.2 404 链接换 G_research §7.1 镜像。
- G 二轮/lead 回改后的脚本实测全部通过（line/asym、box、scatter Access double、formats、fallback、adapted、ai 拒绝）。
