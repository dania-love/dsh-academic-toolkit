# MATLAB 使用（学术绘图插件 · 迁移升级版）

> 2026-12-23 熟练度实验：从 `scripts/paper_figure_matlab.py` 迁入并升级为 v2 引擎。
> 本目录只放 MATLAB 相关的东西：脚本、示例、spec 模板、提示词模板、使用说明。

## 0. 环境要求

- **MATLAB**（需自行安装并授权；作者环境用 R2025b 25.2.0.2998904 验证过）。`-batch` 无界面可用，`exportgraphics` 可导出矢量 PDF 与 300 dpi PNG。
- 调用方：任意 Python 3（引擎只用标准库）。MATLAB 可执行文件用 `--matlab` 或环境变量 `MATLAB_EXE` 指定；未指定时取 PATH 里的 `matlab`。
- 每次 `-batch` 启动 MATLAB 需十几秒到几十秒（作者环境冷启动约 38.7 s）；批量画图时把多张图写进一个 `.m` 里一次跑完更快。

## 1. 快速用法（一条命令出一张图）

```text
python paper_figure_matlab.py ^
  --data data.csv --x step --y loss,acc --type line^
  --xlabel "Training step" --ylabel "Value" --legend "Loss,Accuracy"^
  --style acad --venue ieee-tran --layout single^
  --outdir out --stem fig_loss --formats pdf,png --dpi 300
```

## 2. 图型（--type）

| 图型 | 说明 | 备注 |
| --- | --- | --- |
| `line` | 折线（多序列自动多色） | 默认 |
| `line_symbol` | 带符号折线 | `-o` 线+空心符号 |
| `scatter` | 散点 | 实心圆点 |
| `bar` | 分组柱状 | 自动按序列分组着色 |
| `area` | 面积图 | 半透明填充 |
| `stem` | 针状图 | 单序列 |
| `box` | 箱线图 | 每列一箱，中位线着色，'+'标离群 |
| `hist` | 直方图（pdf 归一化） | `--bins N` 可设柱数 |
| `heatmap` | 热图（`imagesc`） | 需 `--matrix-csv` 数值矩阵；可 `--xlabels/--ylabels` |
| `subplots` | 多面板 | 请用 `--spec`（见 §4） |

## 3. 样式与版式

- `--style acad`（默认）：Times New Roman、无上/右边框、刻度向内、显式 axes Position 防 300 dpi 导出裁切；加 `--grid` 才开浅点线网格。
- `--style default`：MATLAB 默认外观。
- `--style origin`：仿 Origin 版式（全框、向内刻度、次刻度、Times、无网格）——注意这是仿版式，不是 Origin 导出。
- `--venue zh-journal|ieee-tran|ieee-access|none` × `--layout single|double` 决定物理尺寸与字号；也可 `--width-cm --height-cm` 直接给。
- `--logx --logy` 对数轴；`--xlim "0,40" --ylim "0,5"` 轴范围；`--dpi 300`。

## 4. 复杂图：`--spec spec.json`

```json
{
  "figsize_in": [7.0, 2.8],
  "panels": [
    {"position": [0.10, 0.20, 0.36, 0.70],
     "x": [1,2,3,4,5], "series": [{"name":"M1","y":[1,2,3,2,1],"ls":"-","marker":"o","color":[0.0,0.447,0.741]},
                                    {"name":"M2","y":[2,2,2,2,2],"ls":"--","marker":"s","color":[0.85,0.325,0.098]}],
     "xlabel":"Epoch", "ylabel":"Accuracy", "title":"(a) Training curve", "xlim":[0,6], "ylim":[0,5],
     "legend":["M1","M2"], "legend_loc":" southeast ", "grid": true},
    {"position": [0.60, 0.20, 0.36, 0.70], "x":[1,2,3,4,5], "series":[{"name":"bar0","y":[3,5,2,4,1],"type":"bar"}],
     "xlabel":"Group", "ylabel":"Score", "title":"(b) Comparison", "annots":[{"text":"p < 0.01","x":0.05,"y":0.95}]}
  ]
}
```

- `series` 字段：`name`、`y`（必填）；`type`=`bar|scatter|line`（默认 line）；`ls`（`-`/`--`/`:`/`-.`）、`marker`（`o`/`s`/`^`/`d`/`v`/`+`/`x`）、`color`（RGB 0~1）、`lw`、`ms`、`err`（误差数组，画误差棒）。
- `panel` 字段：`position`（归一化 [x y w h]）、`xlabel`、`ylabel`、`title`、`xlim`、`ylim`、`xscale`/`yscale`（`log`）、`box`（`on|off`）、`grid`、`legend`、`legend_loc`、`annots`（`text`/`x`/`y`/`size`/`ha`）。
- 多面板对照排版（对照/枚举/递进）就在 `panels` 里按位置摆；一个 spec 一次 `-batch` 全部渲染。

## 5. 输出

- `<stem>.pdf`（矢量，ContentType vector）、`<stem>.png`（Resolution=dpi）、可选 `eps/svg/tif`。
- `<stem>_paper_figure_matlab.m`：生成的 MATLAB 脚本，可独立 `run(...)` 复跑（留存证据）。
- `<stem>.matlab.meta.json`：引擎、版本、m 文件路径、输入数据 sha256、图型、样式、尺寸、耗时、returncode、输出存在性、stdout/stderr 尾部。

## 6. 已实测（2026-12-23）

- 基础图型 line / line_symbol / bar / area / stem / box / hist / scatter / heatmap 全部 `returncode 0`、PDF+PNG 落盘。
- 防裁切：acad 样式显式设置 axes Position `[0.135 0.165 0.835 0.79]`；不设时 300 dpi 下 y 轴刻度会被裁掉。
- `bar` 报错「X 和 Y 的长度必须相同」→ 柱状数据要列向量 `y0(:)`（脚本已修）。
- `heatmap` 的 `--matrix-csv` 若带表头会解析失败 → 脚本自动跳过非数值行。
- 仿 5G Evolution 论文 Figure 20（IEEE Access 2019）：从 PDF 矢量路径反演出 4 条曲线数据（158 点/条）→ MATLAB 默认模板初版 composite 54.78 → 按参考图实测校准（字号/图例位置/ylim 按刻度回归得 65/线宽 1.9/旧版 MATLAB 色板替换默认色板）后 **v10 composite 90.7**（ssim_ink 0.8704, edge_f1 0.8687, ink_cov 0.919, palette 0.9639, bbox_iou 0.9735）；四曲线逐列 L1 保真 R² = 0.9994/0.9995/0.9996/0.9999，MAE 1.08/1.09/1.21/1.34 px（curve_fidelity_v10.json）。**未达 95% 的如实说明**：剩余差异集中在文字字形与抗锯齿的 1px 级差别（放大对比与 diffmask 实测）；不以对指标过拟合的方式（如字形抖动）刷分。度量脚本：`figure_similarity.py`；以上是作者环境的历史实验结论，新环境未重测。

## 7. 提示词模板（少提示词出图）

```text
用 MATLAB 画 <图型>：数据在 <csv>，x=<列>，y=<列1,列2>，
轴标题 "<x>" / "<y>"，图例 "<名1>,<名2>"，风格 acad，尺寸 <venue>，导出 pdf+png。
```

复杂图：

```text
用 MATLAB 按 spec（见 MATLAB使用/README.md §4）画多面板图：<贴 spec JSON 或描述每个 panel>。
```

## 8. 诚实边界

- 引擎覆盖常见论文数据图（折线/柱/散点/面积/针图/箱线/直方/热图/多面板 spec）；不渲染示意图、架构图、流程图、照片、显微影像。
- 版式预设是通用学术风格，不是某一本期刊的精确模板；投稿前按目标期刊人工核对字号、物理宽度、图注样式。
- 相似度 composite 是工程代理指标（墨区 SSIM + 边缘 F1 + 墨量 + 配色 + 外接框），不等同人眼判断；只用于同图迭代比较。

## 9. 从旧位置迁移

旧路径 `scripts/paper_figure_matlab.py` 仍可用（兼容入口，自动转发到本目录）。新代码请直接调用本目录脚本。

## 8. 自动矢量重绘：auto_redraw.py（2026-12-24 新增，168 张实验固化为工具）

把熟练度实验的「矢量图元反演 → MATLAB 自动重绘 → 相似度度量 → 参数扫描选优」封成一条命令，适用于论文 PDF 里的数据图/曲线图（矢量或字体字形的图；扫描位图不适用，需先 OCR/数字化）。

配套文件（同目录）：
- `auto_redraw.py`：主工具（子命令 `extract` / `render` / `score` / `redraw` / `best`）
- `figure_similarity.py`：相似度度量 v2（`composite = 0.15·墨区SSIM + 0.40·edgeF1(2px) + 0.15·墨量覆盖 + 0.10·配色 + 0.20·外接框IoU`；`--selftest` PASS 可用）
- `examples/auto168_best_params.json`：168 张实验里逐图最优参数乘子（cw/sw/gw/ms/ts/dl）与得分（**2026-12-24 v55 更新**：基于 geom12/15/16/19/21/23/25 + 位图贴回 + dash_light（含周期保护）+ 旋转文字 + 子路径拆分 + 贝塞尔等值线 + clip scissor + images xref fallback + 画布对齐参考尺寸 + 文字颜色 + 字形 FaceAlpha；119/168 条有参数，49 条为 base/{}；`auto168_best_params.meta.json` 记来源；`auto_redraw.py best --idx N` 可查）

用法（一条命令出图 + 度量 + 可选校准）：

```text
python auto_redraw.py redraw ^
  --pdf "D:\path\paper.pdf" --page 11 --rect 23.5,64.7,271.5,259.4 ^
  --outdir out --stem fig20 --ref "D:\path\ref.png" --calibrate
```

| 子命令 | 作用 |
|---|---|
| `extract` | 从 PDF 指定页/裁剪框（pt，x0,y0,x1,y1）抽矢量图元 → `<stem>.geom.json`（缺 PyMuPDF 时可用 `DSH_PY` / `AUTO_REDRAW_PYLIBS` 指定解释器与库目录） |
| `render` | 读 geom → 生成 `<stem>.m` → MATLAB `-batch` → `<stem>.png`（画布 = 裁剪框pt × 200/72） |
| `score` | 用 `figure_similarity.compare` 对比参考图/生成图 |
| `redraw` | extract + render 一步；`--calibrate` 再跑 8 变体（ts090/cw085/cw115/sw120/ms085/gw075/ms115/cw130）一次 `-batch`，评分取最优并重新渲染 `<stem>.best.png/.best.m` |
| `best --idx N` | 打印 168 张实验里第 N 张的最优参数与得分（读 examples 表） |

实测（2026-12-24，idx 156 隐藏层向量曲线）：
- 默认 render → score **94.41**（ssim_ink 0.9045 / edge_f1 0.9176 / cov 0.9656 / pal 0.9737 / bbox 0.9959）
- `--calibrate` 8 变体（一次 MATLAB 启动 87.3 s 总耗时）：best = cw115，94.80（与实验 best `cw115+sw120` 94.93 差 0.13，因工具只做单因素扫描；组合扫描在实验 calib5 里）
- 168 张全量实验分布（v10）：中位 87.69、均值 86.51、≥90 58 张、≥85 111 张、≥95 3 张（85/111/132）、最低 70.18

诚实边界：composite 是工程代理指标，不是人眼等价；自动重绘**未达逐图 >95%**（v12：168 张中 35 张 ≥95、121 张 ≥90、138 张 ≥85，中位 91.91、均值 90.59、最低 73.58、最高 97.86），不要把单个成功案例当普遍能力。逐图最优参数表是「在实验 168 张 ref_clean 上」得到的经验值，新图仍需自行 `--calibrate`。

**2026-12-24 v11/v14 两次根因修复（重要）**：① v11：`extract` 的相交判定原来用 `if not r.intersects(rect): continue`，对「零面积矩形」（height=0 或 width=0 的纯水平/垂直线段，例如 151 的灰框 `.14902` 色 `.105pt`）恒为 False → 整条线段被跳过；现改为线段型 rect 走 `is_line` 分支（水平看 y 范围、垂直看 x 范围）→ 140/168 张提升。② v14：`path_points` 把一条 drawing 内多条互不相连的线段（如 99 的竖网格线）首尾相接画出斜线伪影；新增 `path_points_split` 按不连续点切子路径，curves/segs 逐子路径处理 → 66 张提升。最新分布（v37，与 v36 相同）：168 张中 70 张 ≥95、151 张 ≥90、165 张 ≥85，中位 94.51、均值 93.78、最低 81.24、最高 98.30（v37 对 94.5–95 的 15 张做 10 变体扫描：0 更新，该分段参数饱和）。**结论：自动重绘未达逐图 >95%（70/168）**；剩余 98 张差距在渲染层（线宽墨量、标记形状、字形逐像素），十条根因修复 + 多轮参数扫描已到边界（v38 对最低 14 张再扫 geom7 12 变体 → 0 更新）。⑮ v39 贝塞尔等值线：含 `c` 段的描边曲线即使 items 2~3 或宽<10pt 也是曲线 → curves 条件加「含 c 的 items>=2 且 (w>10 or h>10)」；50 88.33→88.99、51 89.91→90.38、≥90 152 张、均值 93.79。 ⑯ v40 clip path 裁剪：PDF 用 clip（extended drawings 的 scissor）把跨面板长曲线裁到面板内；extractor 跟踪 clip（按 level 作用域）按 scissor 裁剪曲线 → 146/147 87.46→96.02、91→91.48、134→96.10、150→96.33 等 12 张提升；中位 94.77、均值 93.92、≥95 72、≥90 154。 ⑰ v41 对最低 18 张在 geom21 上 8 变体扫描：5 张提升（114→81.47、152→85.88、153→87.97、146/147→96.46）。 ⑱ v42 images xref→file fallback：geom12+ 的 images 只记 xref 没记 file（v25 只在 geom7 写了 file）→ make_m 只画带 file 的，嵌图全丢；按 xref 回查 geom7/<idx>.json 的 file 映射后（注意本文件需 import json，否则 fallback 被 except 吞掉），121 93.18→95.48、71→88.71、74→96.31、75→97.89；≥95 73、中位 94.785、均值 93.95。 ⑲ v43 dash_light 周期保护：dashes[0]<1.0 会把 dash-dot（长周期，如 117 的 [0.31675,2.534,3.8011,2.534]）也当微点线淡化 → 加 sum(dashes)<3.0；89 91.77→93.17、mean 93.960。 ⑳ v44 clip scissor 与 rect 不相交则跳过：34 的 59 个画布外 rects 来自 scissor 在 rect 外的 drawing → 34 90.01→97.29、122 95.61→96.94；≥95 74、中位 94.80、均值 94.01。 ㉑ v45 细化只对填充类跳过 → 仅 123 96.00→96.24（v44 的 34/122 已保留）。 ㉒ v46 画布对齐参考 PNG 尺寸：geom W/H 比 ref 小 1~2px（166/168 张）→ 输出被 resize 扣分；W/H 设为 ref 像素尺寸后 38 张提升（58→96.29、66→95.54、98/99→92.20、43→95.94、36→96.23、78→95.36、86→95.66 等）；≥95 82、中位 94.95、均值 94.28。 ㉓ v47 画布对齐后用 15 变体重扫 86 张 <95（calib45，1290 个 .m）→ 43 张提升：98/99→95.13、140→95.77、95→96.45、93→96.57、141→95.47、90→95.48、76→95.48、117→85.16 等；≥95 97、中位 95.155、均值 94.57、全部 ≥80。 ㉔ v48 93–95 段 14 变体中间系数扫描（calib46，560 个 .m，含 ts095/ts105/cw090/cw105/ms090/sw110/gw090…）→ 7 张提升：69/70→95.33、0→95.43、55→95.10；≥95 **101**、中位 95.235、均值 94.60。 ㉕ v49 对 <95 的 67 张做 15 个细系数变体（calib47，982 个 .m）→ 8 张提升：89→93.89、153→88.66、152→86.27、23→95.07、80→95.13、22→94.93 等；≥95 **103**、中位 95.235、均值 94.61。 ㉖ v50 画布 ±1px 微调（calib48，65 张 × 4：minus1/plus1x/plus1y/plus1xy，260 个 .m）→ 3 张提升：37→95.70、71→89.19、116→91.32（均 minus1）；≥95 **104**、中位 95.28、均值 94.62。 ㉗ v51 字形 FaceAlpha 抗锯齿（小尺寸深色 rect 加 FaceAlpha 0.55/0.70/0.85，calib49，25 张×3=75 个 .m）→ 2 张提升：22→95.14、21→94.94（fa070）；≥95 **105**、均值 94.623。 ㉘ v52 文字颜色：extract 记 text 的 span color（_hex_to_rgb）、make_m 按原色渲染（此前硬编码 [0 0 0]）→ 4 张提升：109→98.14、142→96.80、141→95.69、0→95.44（28 张变差回落）；均值 94.634。 ㉙ v53 网格点线线宽：59–63 手改 .m 试线宽 0.3/0.4/0.5 → 60 90.62→90.81（: + 0.40）、63 91.56→91.93（lw 0.30）；均值 94.6375。 ㉚ v54 geom25（文字颜色）+各自 v53 参数重渲 61 张 <95 → 1 张提升：166→89.15；均值 94.6385。 ㉛ v55 94–95 段 21 张局部网格（cw±0.05×ts±0.025，189 个 .m）→ 1 张提升：81 94.88→94.91（cw 0.55, ts 0.975）；参数已达局部最优，均值 94.6387。 ㉜ v56 对 9 张（116/24/68/127/91/49/46/130/1）试 sw/ms 8 变体（72 个 .m）→ 0 张提升（短线段 0.3pt 与 × 标记尺寸非瓶颈）。 ㉝ v57 关闭 scissor-skip（v44 规则误伤 40 张，15/117 全空）→ geom26 重抽（与 geom21 非 text 一致 + 文字颜色）；40 张重渲 → 8 张提升：123→97.80、11→98.20、7→96.66、19→96.83、118→96.67、10→95.50、85→97.56、111→98.18；中位 95.325、均值 94.669。 ㉞ v58 geom26 全量重渲 168 张（calib55，168 个 .m）→ 15 张提升：126→96.38、125→97.17、8→97.32、77→95.77、129→95.62、108→**98.50**（新最高）、5→95.90 等；中位 95.345、均值 94.706。（v36 把 v35 的文本新逻辑用于全部 168 张：geom16 重抽 85 张 texts 变化，calib32 用各自 v35 参数渲染 → 19 张提升、66 张变差 → 逐图取优）。⑭ v35 旋转文字与合并刻度：旋转行整行合并成一个 text（记 rot + 中心锚点），make_m 用 HorizontalAlignment center/VerticalAlignment middle/Rotation 渲染；水平 span 按字符 y 中心聚簇再按 x 间隙切分（把混进 x 刻度 span 的 y 轴 0 归回 y 轴）。18 张含旋转文字的图重抽：154/155 91.36→92.38、158/159 95.13→96.50、160/161 89.72→90.31、162/164 94.87→94.97、165 93.62→93.82、167 88.83→92.82；59–64 在旧 geom 的 m 上只替换旋转标签行：59 90.45→90.94、60 90.04→90.62、61/62 90.45→90.95、63 90.97→91.56、64 84.85→85.44。⑬ v33 修复 dash_light 只作用于 segs 的漏口：curves 里的亚 1pt 点线（如 98 的 15 条 0.2pt 网格线 dashes=[0.29682,2.3746]）此前没淡化 → curves 也应用 dash_light；34 张试 dl055/dl075 → 11 张提升：128 92.99→95.08、127→91.45、51→89.89、49→91.38、48→88.53、88→94.44、92→94.32、98/99→89.23、50→88.20、89→91.52。⑫ v32 对剩余 68 张（geom9）做 10 变体扫描（calib24，680 个 .m）→ 6 张提升：134 94.20→95.26、42 94.95→95.17（新达标）、151→84.26、167→88.83、162/164→94.87。⑪ v31 对 v30 采用 geom12 的 54 张做 10 变体扫描（calib23，540 个 .m）→ 46 张提升：17 84.58→86.95、96 94.13→95.22、94 94.00→95.05、20 96.23→96.89、111→98.15、149→98.30 等。⑩ v30 修复 fill 路径内多字形：一个 `type="f"` 路径常含多个独立字形轮廓（子路径），原用 `path_points` 拼成一条折线画一个 patch → 字形互相覆盖成乱码；改用 `path_points_split` 每个子路径单独成 rect（150/168 张 n_rects 变化；与 v29 逐图取优：140 80.61→91.80、67 90.72→96.47、17 79.22→84.58、149 94.28→98.11、2 94.13→97.15、108 95.20→98.19…；96 张变差被回落保留旧分）。⑨ v29 放宽曲线高度过滤（`rr.height > 4` → `> 0.5`）：151 的 75 条极平坦曲线（高 0.9~3.6pt）此前全被丢弃，修正后 151 的 edge 0.7532→0.8739、composite 83.55→83.87。全量 geom9 重抽，27 张 n_curves 变化，逐图取 v28/v29 较优（8 张提升、19 张变差被回落保留旧分）。⑧ v28 微点线淡化：PDF 里 0.2pt 黑点线（dashes on<1pt）抗锯齿后显浅灰，照源色画会变粗黑棋盘格 → `make_m` 新增 `dash_light`（颜色向白混 α），`--calibrate` 的 VARIANTS 含 dl055/dl075，逐图择优：152 80.92→85.31、153 83.75→87.56、141 90.87→93.07、129 94.41→95.12、131 95.75→96.05（注意逐图有升有降，130/116/127 变差 → 必须逐图试）。**注意**：MATLAB `-batch` 跑完要查 `tasklist | grep -i matlab`——曾遗留 190 个 MATLABWindow.exe（17 GB）致 OOM，清理后恢复。⑦ v25 修复嵌入位图：22/168 张图含位图（如 9 的浅橙/浅绿背景带 315×162），此前从未绘制 → extract 记录 xref 并导出到 `images/`，make_m 用 `image([x0 x1],[y0 y1],imread(...))` 贴回（`imread` 不能带 BackgroundColor 参数）。10 张提升：75 83.64→97.12、9 84.11→95.80、105 86.44→94.95、87 84.29→91.27、106/107 90.91→95.63、71 83.56→87.32、74 91.57→95.12 等。⑥ v24 修复小描边标记：`type="s"`、items>=4、≤12pt、近正方形（如 42 的红色圆点 3.3×3.3pt 1.33 宽）此前被 curves 分支 width>10 过滤 → 新增规则写入 markers（stroke:True）；66/168 张新增 2615 个描边标记，17 张提升（1 89.12→91.26、46 91.45→93.51、157 97.86→98.30）。⑤ v22 对 85–95 段 110 张做 16 变体细线宽扫描：77→95.23（ts090_cw055）新达标；`--calibrate` 的 VARIANTS 已补细线宽档（cw045~cw125、ts090_cw060/070）。④ v20/v21 细线宽扫描（cw 0.45~1.25 九档）：粗网格（±15%）漏掉细线区间，细扫后 10→95.13（cw060）、145→95.04（cw095）、40→95.04（cw050）新达标；146/147 84.14→86.98（cw045）。③ v16 新增 dashes 修复：PyMuPDF `get_drawings()` 的 `dashes` 字段（如 `[ 4.763 2.858 ] 0` = 虚线、4 项 = 点划线）此前被抽取器丢弃 → 虚线/点线全画成实线（74/168 张有 dashes）；新增 `parse_dashes()` 挂到 curves/segs，`make_m` 的 `_dash_style` 映射 `--`/`:`/`-.`（注意 MATLAB 合法值只有 `- -- : -.`，写 `dashdot` 会报错）→ 43 张提升（152 74.91→80.92、153 77.73→83.71、128 86.99→92.18、129 90.35→94.41）。实测 `redraw --stem t152` 得 80.92，与实验一致。实测 `redraw --stem t151` 83.34、`t099` 85.26，与实验一致。

## 9. 进阶实测：导出（2026-12-24，`knowledge/10` 有完整记录）

| 方式 | 实测产物 | 结论 |
|---|---|---|
| `print(fig,'-dpng','-r300',path)` | 1200×900 px，DPI 299.9994 | 按 figure 尺寸 × dpi；**保白边**用这个 |
| `exportgraphics(fig, path,'Resolution',300)` | 1170×880 px，DPI 300 | tight 裁白边（4×3 in 裁掉 30×20 px）——与此前 168 张实验一致；**要紧裁**用这个 |
| `print(fig,'-depsc2','-painters',path)` | 6344 B EPS（`%!PS-Adobe-3.0 EPSF-3.0`） | 矢量 EPS 可用 |
| `print(fig,'-dpdf','-painters',path)` | 11254 B PDF | 矢量 PDF 可用 |
| `exportgraphics(fig, pdf,'ContentType','vector')` | 11264 B PDF | 矢量导出可用 |
| `yyaxis left/right` | 左右双轴曲线正常 | MATLAB 双 Y 原生可用（Origin 没有等效一行命令） |
| 图例位置 | `legend(...,'Location','southoutside'/'northoutside'/'eastoutside')` | 盖数据时移到外部（官方属性表，未单独实测本机） |
