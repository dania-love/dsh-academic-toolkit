# 10 · Origin / MATLAB 进阶成图：外部检索学习 + 本机实测

> 2026-12-24 · 来源两路：① 外部检索（CSDN 搜索摘要 / OriginLab 官方文档 / GitHub 开源项目 / MathWorks 文档）；② 本机 Origin 2026 COM + MATLAB R2025b 实测（`D:\dsh-local\data\academic\proficiency\experiments\adv_probe\`）。
> 阅读提示：CSDN 页面直接抓取返回 HTTP 521（平台反爬），下文 CSDN 条目的内容来自搜索返回的摘要文本；**标「实测」的都在本机跑过并给出结果文件**；标「官方」的只读了官方文档/帮助页摘要，未逐条实测；标「未验证」的别当结论用。

## 1. 从 CSDN / 社区学到的（外部经验）

| # | 要点 | 来源 | 我们的处理 |
|---|---|---|---|
| 1 | **Origin 每张图都重复调格式很费时 → 把调好的图存成模板**（File → 保存模板为 → 类别 UserDefined），以后新建图直接套模板，字体/刻度朝内/闭合框线/边距全继承；官方教程另有「标准模板 vs 可克隆模板」两类 | [CSDN：origin 设置模板](https://blog.csdn.net/a2457003982/article/details/148149170)（摘要）、[OriginLab 6.1.4 Plot from User Defined Graph Template](https://docs.originlab.com/tutorials/plot-user-template/zh/)（官方） | 记入 §4；本机实测通过 COM 能建完整版式（batch_origin 已有 40+ LabTalk 命令实测），模板保存入口仍走 GUI（未自动化验证，标未验证） |
| 2 | **Origin 科研绘图四步法：数据层 → 绘图层 → 美化层 → 输出层**；调整坐标轴范围时 Origin 默认会重新锚定图形位置（图会整体平移），不要用鼠标拖拽代替精确设置 | [CSDN：Origin 科研绘图进阶](https://blog.csdn.net/weixin_30580341/article/details/95602700)（摘要） | 把「不要鼠标拖」写进少提示词模板（用 LabTalk 设 `layer.*` 而不是拖）；实测中确实用 `layer.left/top/width/height` 固定几何 |
| 3 | **MATLAB 一键美化收尾**：统一字体/线宽（`fontSize`、`lineWidth`）、规范坐标轴/标题/标签/图例/colorbar、按厘米精确控制尺寸（`sizeObject="axes"` vs `"figure"`）、导出 PDF/PNG/FIG/SVG；3 个坑：默认导出按整个 figure 尺寸算、`figure` 尺寸 ≠ `axes` 尺寸 | [GitHub：Achuan-2/matlab_beautifyFigure](https://github.com/Achuan-2/matlab_beautifyFigure)（官方仓库 README） | 与我们的「显式设置 axes Position 防裁切」同源；写进 §3 配色/几何节；本机未安装该工具（不擅自装），只吸收方法 |
| 4 | **MATLAB 字体/标题/图例自定义**：单独给 xlabel/ylabel/legend 设 `FontName/FontSize/FontAngle`，别只设 `gca.FontName` | [CSDN：MATLAB 绘图字体样式与颜色自定义全攻略](https://blog.csdn.net/weixin_31423955/article/details/161942017)（摘要） | 我们的 `auto_redraw.py` 与 `paper_figure_matlab.py` 已单独设 FontName；再补一条：tick label 用 `ax.XAxis.FontName`（R2025b 可用，未实测） |
| 5 | **Nature 柱状图美化 3 个细节**：① 颜色是第一视觉编码（取色器/ColorCopy 抽原图 RGB；MATLAB RGB 范围 0–1，截图给的是 0–255）；② 去顶/右边框 `ax.Box='off'`（或只留左/下轴）让图透气；③ 刻度方向：向外 `TickDir='out'` 把刻度值与绘图区分开，向内 `in` 显拥挤；④ 字号统一（刻度/轴标签/图例/注释同族同大小） | [CSDN 文库：科研绘图避坑指南（Nature 柱状图 3 个细节）](https://wenku.csdn.net/column/9ocpnip589i)（摘要） | 「Box off / TickDir」方向是风格选择（期刊不一），不写死；写进「什么该统一、什么看刊」；RGB 0–1 已在知识文档里 |
| 6 | **配色**：期刊色板（nature/science/cell/ieee/general/okabe-ito/wong）一套代码切换；论文图优先色盲友好（Okabe-Ito、Wong 6 色） | [GitHub：期刊配色方案](https://github.com/yuanchen-home/cumcm-step-review/blob/main/assets/%E6%9C%9F%E5%88%8A%E9%85%8D%E8%89%B2%E6%96%B9%E6%A1%88.md)（仓库文件） | 我们 knowledge/08 已有 Okabe-Ito 8 色；补充「IEEE 论文常用 #0072BD/#D95319/#EDB120/#7E2F8E/#77AC30/#4DBEEE/#A2142F」作参考（来自该仓库，非官方标准） |
| 7 | **Origin 轴断点**：Axis Dialog → Breaks → Number of Breaks（每轴最多 7 个）；LabTalk `layer.x.breaks.enable=1; layer.x.breaks.count=2; layer.x.break#.from/to/pos` | [OriginLab Multiple Axis Breaks](https://originlab.jira.com/wiki/exportword?pageId=21692605)、[Layer.Axis.Breaks 对象](https://cloud.originlab.com/doc/ja/LabTalk/LabTalk/Layer.Axis.Breaks_(object).html)（官方文档） | **本机实测见 §2：enable/count/from/to 返回 OK 但图不变；必须补 `layer.x.breaks.symbol=1`（与 `half`）才真正渲染**——官方文档没写这个坑，是本机实测发现的 |
| 8 | **Origin 双 Y 轴**：自 Origin 2023 起 Line Series 可在同一 layer 内显示两个不同标度的 Y 轴（右轴端点按自己的数据范围缩放）；官方「双 Y 图」走 双图层 Y-Y 或 Double-Y 模板 `DblY.OTP` | [OriginLab FAQ-1149](https://www.originlab.com/doc/en/Quick-Help/Create-DoubleY-LineSeries)、[Double-Y Graph 文档](https://docs.originlab.com/origin-help/double-y-graph/ja/)（官方） | **本机实测见 §2：`layer.y2.showaxes=3` 只把右轴标度打开（默认与左轴同标度，两条曲线不会自动分轴）；`layer.y2.type=2` 不会变成第二 Y 轴，反而把轴搞成对数混合，不能这么写**。双 Y 正确路子：两个 layer（`layer -n <graph>!layer2;` OK）+ 各自 plot，或 GUI 模板 |
| 9 | **Origin 导出矢量/可编辑文字**：EPS 选 Use Built-In Fonts；PDF 选 Fonts Embedded；若 PDF/EPS 字体扭曲，在 Command Window 设 `@TO = 2` 强制文字走多边形再导出（注意导出后文字不可再编辑） | [OriginLab FAQ-795](https://docs.originlab.com/quick-help/exp-editable-text-eps/)、[FAQ-804](https://docs.originlab.com/quick-help/export-pdf-prob/)（官方） | 记入 §4（未在本机实测 `@TO=2`）；我们的 expGraph 导出 PDF/PNG 已实测通 |
| 10 | **MATLAB 导出**：`print -dpng -r300` 按 figure 尺寸给像素；`exportgraphics` 默认 tight 裁边（我们此前已实测它裁白边）；PDF/EPS 想保持矢量用 `-painters`；`-bestfit`/`-fillpage` 控页面；`PaperPositionMode='auto'` 让导出=屏幕所见 | [MathWorks print 文档](https://ww2.mathworks.cn/help/matlab/ref/print.html)、[MathWorks 保存图像/矢量](https://ww2.mathworks.cn/help/matlab/creating_plots/saving-your-work.html)（官方） | **本机实测见 §2：**print PNG 300 dpi → 1200×900；exportgraphics PNG → 1170×880（tight 裁 30×20 px）；`-depsc2 -painters` 出 6.3 KB EPS；`-dpdf -painters` 出 11 KB PDF；exportgraphics PDF vector 出 11 KB |
| 11 | MATLAB 图例位置：`'northoutside'/'southoutside'/'eastoutside'/'westoutside'/'bestoutside'` 等（外部）、Orientation 控制纵向/多列 | [MathWorks Legend 属性](https://ww2.mathworks.cn/help/matlab/ref/matlab.graphics.illustration.legend-properties.html)（官方） | 记入「少提示词模板」：图**挤**就换 legend 到 outside，别硬压图内 |

## 2. 本机实测记录（2026-12-24，`experiments/adv_probe/`）

所有脚本用 `python`（Origin COM 需 win32com）+ `<MATLAB_INSTALL>\bin\matlab.exe -batch`。

### 2.1 Origin 2026（COM `Origin.ApplicationSI`，`origin_common.Origin`）

| 试的写法 | 返回 | 结果/图 | 结论 |
|---|---|---|---|
| `newbook name:=adv1 options:=2;` | FAIL | — | `options:=2` 本机不接受；用 `newbook name:=adv1;` OK |
| `col(1)={...}` 20 个值 | OK | — | 数据写入 OK（注意别写成 `{{...}}`，那是错格式） |
| `plotxy iy:=(1,2:3) plot:=200 ogl:=<new>;` | OK | `p2_twoY_left.png` | 两曲线进同一层，全部走左轴（默认同标度） |
| `layer.y2.showaxes=3;` | OK (ev=3) | 右轴显示出来，但刻度仍是左轴的 0–100 | **只开显示，不换标度** |
| `layer.y2.from=0; layer.y2.to=100; layer.y2.type=1;` | OK | `p4_y2_sets.png`：右轴 0–100 与左轴同，两曲线仍叠在同一标尺 | `y2` 可设，但两条曲线**不会自动分轴** |
| `layer.y2.type=2;` | OK | `p3_twoY_try2.png`：Y 轴变对数混合（1e-10..100），图乱 | **不能当双 Y 用**；别抄网上「type=2 是双 Y 轴」的说法 |
| `layer -n <graph>!layer2;` | OK | `page.nlayers=2.0` | 可建第二层；但第二层数据绑定未自动，没继续（标未验证） |
| `layer.x.breaks.enable=1; layer.x.breaks.count=1; layer.x.break1.from=5; to=6;` | 全部 OK、ev 读回 1/1/5/6 | **与不设断轴导出图逐像素相同（diff=0）** | **只设这些不生效！** |
| 再加 `layer.x.breaks.symbol=1; layer.x.breaks.half=5;` | OK | `p7_break_v2.png`：X 轴 5–6 出现 `//` 断号，曲线在断口断开（diff 4266 px vs 无断轴） | **断轴生效的充分组合**：enable=1 + count=1 + break1.from/to + **breaks.symbol=1** + half |

### 2.2 MATLAB R2025b（`probe5_matlab_export.m`）

| 导出方式 | 产物 | 实测 |
|---|---|---|
| `print(fig,'-dpng','-r300',...)` | `m_png300.png` | **1200×900 px，DPI 记为 299.9994**（4×3 inch × 300） |
| `exportgraphics(fig, png,'Resolution',300)` | `m_exportgraphics.png` | **1170×880 px**，DPI 300 —— tight 裁掉 30×20 px 白边（**与之前 168 张实验一致**） |
| `print(fig,'-depsc2','-painters',...)` | `m_eps.eps` | 6344 B，头 `%!PS-Adobe-3.0 EPSF-3.0`，Creator MATLAB 25.2.0.2998904 R2025b |
| `print(fig,'-dpdf','-painters',...)` | `m_pdf.pdf` | 11254 B |
| `exportgraphics(fig, pdf,'ContentType','vector')` | `m_exportgraphics.pdf` | 11264 B |
| `yyaxis left/right` 双 Y | `m_png300.png` 等 | 曲线/左右轴都画出，无报错（MATLAB 双 Y 原生可用） |

## 3. 凝练：一条「少提示词」进阶配方（按需给）

> 用户只贴数据 + 一句话时（例如「画一张论文用的双 Y 折线，左边 loss 右边 lr」），默认走：
> 1) 引擎：MATLAB 首选（双 Y `yyaxis` 原生；`-dpainters` 矢量；`--style acad`）；要 Origin 模板/工程文件才 Origin；
> 2) 版式：白底、黑轴、刻度朝内（或按目标刊）、轴有量+单位、字号 ≥8 pt、同图同字体（英文 Times/Arial，中文微软雅黑/宋体）；
> 3) 配色：Okabe-Ito 8 色或 IEEE 7 色（区分度优先，≤6 类；同变量全文同色）；
> 4) 图例：默认 inside；盖数据就换 `southoutside` / `northoutside` / `eastoutside`（MATLAB legend Location）；
> 5) 导出：`print -dpng -r300`（要留白）/ `exportgraphics ... Resolution 300`（要紧裁）二选一；矢量 `-dpdf -painters` 或 `exportgraphics PDF vector`；
> 6) 复现：脚本 + 数据 CSV + meta 一起留（我们的 paper_figure_matlab.py / auto_redraw.py 已自动留 `.m` + `.meta.json`）。
> 断轴：MATLAB 无原生命令（需手绘遮罩，标未验证）；Origin 用 §2.1 的充分组合，别只写 enable。

## 4. 仍需 GUI / 未验证清单（别当已实现）

- Origin 模板保存（File → 保存模板为 → UserDefined）、@TO=2 字体转曲、Double-Y 模板 `DblY.OTP`、双图层右 Y 的数据绑定 → **未在本机自动化验证**。
- MATLAB `ax.XAxis.FontName`（R2025b，轴刻度字体独立设置）→ 未实测。
- CSDN 页面原文 → 本机网络直抓 521，只能读搜索摘要；具体参数名以官方文档与本地实测为准。
