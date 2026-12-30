# Origin / MATLAB 绘图一页速查（cheatsheet）

> 来源：`MATLAB使用/README.md`、`origin使用/README.md`、`specs/figure_rules.json` 与归档实验报告。标 **实测** 的可点回源；标 **经验** 的是行内做法。历史路径仅为实验出处，不在运行依赖里。

## 1. 入口

| 引擎 | 脚本 | 解释器 | 软件 |
| --- | --- | --- | --- |
| MATLAB R2025b | `MATLAB使用/paper_figure_matlab.py` | 任意 Python 3 | 用 `MATLAB_EXE` 或 `--matlab` 指向 matlab 可执行文件（作者环境实测 R2025b 25.2.0.2998904） |
| Origin 2026 | `origin使用/paper_figure_origin.py` | **必须带 win32com**（`WIN32_PY` 或当前解释器） | 已安装 Origin 2026；COM `Origin.ApplicationSI`（作者环境实测） |
| matplotlib（仅回落） | `scripts/paper_figure.py` | 同左 | 用户明确点名或两引擎不可用时才用（默认优先 MATLAB/Origin） |
| 度量 | `MATLAB使用/figure_similarity.py` | 任意 Python 3（需 numpy/Pillow/scipy/skimage） | `sim_metrics_v2.py` 属作者实验脚本，不在本包 |

## 2. MATLAB 引擎速查（实测）

```bash
python "MATLAB使用/paper_figure_matlab.py" ^
  --data data.csv --x step --y loss,acc --type line ^
  --xlabel "Training step" --ylabel "Value" --legend "Loss,Accuracy" ^
  --style acad --venue ieee-tran --layout single ^
  --outdir out --stem fig_loss --formats pdf,png --dpi 300
```

| 项 | 值/用法 |
| --- | --- |
| `--type` choices（`--help` 实测） | `line bar scatter line_symbol area stem box hist heatmap subplots`（无 `errorbar`；误差棒走误差列或 spec `err`） |
| `--spec spec.json` | 多面板：`figsize_in`、`panels[]{position,x,series[],xlabel,ylabel,title,xlim,ylim,xscale,yscale,box,grid,legend,legend_loc,annots}`；`series{name,y,type(bar|scatter|line),ls,marker,color,lw,ms,err}` |
| `--style` | `acad`（默认：Times、无上/右边框、刻度向内、显式 axes Position 防裁切、`--grid` 才开浅点线）｜`default`｜`origin`（仿 Origin：全框、向内刻度、无网格、Times） |
| `--venue` × `--layout` | zh-journal 8.0cm/字号 8.5/线 0.9；ieee-tran 8.89/8.0/0.75；ieee-access 8.51/8.0/0.75；none 12.0/10.0/1.0；`double` 宽=宽×2+0.4cm |
| 其他 | `--xlim "--" --ylim "--" --logx --logy --width-cm --height-cm --error auto|none --matrix-csv --xlabels --ylabels --bins --dpi --formats` |
| 输出 | `<stem>.pdf`（vector）、`<stem>.png`（dpi）、`<stem>_paper_figure_matlab.m`（可 `run` 复跑）、`<stem>.matlab.meta.json` |
| 坑 | bar 要列向量 `y0(:)`（已修）；heatmap CSV 表头自动跳非数值行（已做）；`exportgraphics` 会 tight 裁白边→要留白用 `print(fig,'x.png','-dpng','-r300')` / `print(fig,'x.pdf','-dpdf','-painters')`；冷启动约 38.7 s，批量图合并一个 `.m` |

## 3. Origin 引擎速查（实测）

```bash
python "origin使用/paper_figure_origin.py" ^
  --csv data.csv --type line --x step --y loss,acc ^
  --xlabel "Training step" --ylabel "Value" --legend "\\l(1) Loss||\\l(2) Accuracy" ^
  --outdir out --stem fig_loss --formats pdf,png
```

| 项 | 值/用法 |
| --- | --- |
| `--type` → plot code | line 200 / scatter 201 / line_symbol 202 / bar 203 / area 204 / box 206 |
| 已实测参数 | `--xlabel/--ylabel/--title`、`--xlim "--" --ylim "--"`、`--logx --logy`（`layer.x/y.type=2`）、`--grid`（`grid.show=3`）、`--line-width`（`set %C -w`）、`--legend`（`||` 分隔多条）、`--no-legend`、`--style acad|origin`、`--progid` |
| **未验证/不可用** | `--width-cm/--height-cm` 未验证成功（`page.width=12` 导出 PNG 仅 6×5 px；脚本不发送、只记 meta.warnings 未应用）；误差棒、多 Y 轴、多面板、参考线、自定义符号未逐项验证 |
| 图例换行 | 须真实 CRLF；字面 `\n` 会竖排/截断（脚本 `||` 已转） |
| 其他坑 | `col(i)={...}` 只收数值、NaN 不行；不依赖 `col(2).lname$`（Execute 返回 False）；首次 Dispatch ~11 s；不主动关闭 Origin 实例 |
| 模板 | 安装根目录顶层 518 个 `.otp/.otpu/.opju`（.otp 144 / .otpu 345 / .opju 29；QA 复核口径：仅顶层，递归 555）；复杂版式走 GUI/模板 |
| 输出 | `<stem>.pdf`、`<stem>.png`（如 3216×2280 @300dpi）、`<stem>.origin.meta.json`（命令样本、export_ok、failed_cmds、warnings） |

## 4. 度量速查

```bash
python "MATLAB使用/figure_similarity.py" --selftest
python "MATLAB使用/figure_similarity.py" --ref ref.png --gen gen.png --out metrics.json
# sim_metrics_v2.py 属作者实验脚本，不在本包
```

- composite = **0.15·ssim_ink + 0.40·edge_f1(2px 容差) + 0.15·ink_cov_sim + 0.10·palette_cos + 0.20·bbox_iou**。
- 自验 PASS 值（实测）：self 1.0 / noisy 0.9928 / blank 0.1342 / random 0.199 / other_chart 0.2617。
- 骗分事实：整图灰度 SSIM 对纯白自验样本 0.9306、对 fig20 ref 0.8178 → 不能单用。
- fig20 v10（`sim_v10.json`）：composite 90.7，ssim_ink 0.8704，edge_f1 0.8687，ink_cov_sim 0.919，palette_cos 0.9639，bbox_iou 0.9735；v1 为 54.78。
- 曲线保真（`curve_fidelity_v10.json`）：4 条曲线 R² 0.9994 / 0.9995 / 0.9996 / 0.9999；MAE 1.08 / 1.09 / 1.21 / 1.34 px；max_abs_err_px 3.5 / 11.0 / 2.5 / 5.0；n_cols 412 / 477 / 474 / 549（**逐列像素比较，R² 是像素坐标，不是数据回归**）。
- 只用于同一张图仿制迭代前后对比，**不跨图比较、不等同人眼**。

## 5. fig20 实测参数速览（复刻 951×817 参考图用）

```matlab
W = 951; H = 817;
fig = figure('Visible','off','Color','w','Units','pixels','Position',[50 50 W H]);
ax = axes(fig, 'Units','normalized', 'Position',[119/W, (H-692)/H, (916-119)/W, (692-70)/H]);
h = plot(ax, x, Y, 'LineWidth', 1.9);
grid(ax,'on'); box(ax,'on');
set(ax,'GridLineStyle','-','GridAlpha',0.15,'LineWidth',0.75,'TickLength',[0.012 0.012]);
xlim(ax,[0 100]); ylim(ax,[0 65]); xticks(ax,0:20:100); yticks(ax,0:10:60);
xlabel(ax,'Distance from center (Km)','FontSize',22.5,'FontName','Helvetica');
ylabel(ax,'Throughput (Mbps)','FontSize',22.5,'FontName','Helvetica');
title(ax,'fade margin = 4 dB','FontWeight','bold','FontSize',19,'FontName','Helvetica');
set(ax,'FontName','Helvetica','FontSize',22,'LineWidth',0.75,'Color','w');
print(fig,'gen_fig20_v10.png','-dpng','-r300');
print(fig,'gen_fig20_v10.pdf','-dpdf','-painters');
```

- 色：`oldColors = [0 0.4470 0.7410; 0.8500 0.3250 0.0980; 0.9290 0.6940 0.1250; 0.4940 0.1840 0.5560]`（R2014b–R2024b 的 MATLAB 默认色序，与本原图 PDF 描边色一致）。作者环境 R2025b 当前默认 gem 前 4 色实测为 `#1171BE #DD5400 #EDB120 #8516D1`（`[0.066 0.443 0.745; 0.866 0.329 0; 0.929 0.694 0.125; 0.521 0.086 0.819]`）。
- 图例框：`Position [0.7108 0.7160 0.2524 0.1750]`（归一化，v9/v10）。
- 轴上限实证：对 `ref_fig20.png` 横向网格线（灰度<235 行占比>0.35）得 y=69.5/117.5/213/309/405/501/596/692.5 px，回归 `px=−9.5786·val+692.167` → 顶边 65.01、底边 −0.03、网格对应 60/50/40/30/20/10；竖网格 x≈119.5/278/438/597/757/915.5 → 0/20/40/60/80/100（步长≈159.2 px）。
- **这些是仿图参数，不是新论文的期刊字号推荐。**

## 6. 交付清单

- [ ] 原生矢量 PDF（`print -dpdf -painters` / `exportgraphics ... 'ContentType','vector'` / Origin `expGraph type:=pdf`）+ 高 dpi PNG（原图，不是 `_951` 缩图）
- [ ] 数据 CSV + 来源/口径说明（反演数据单列标注）
- [ ] 出图脚本 `.m` 或 `.origin.meta.json`（命令样本、输出存在性、returncode/warnings）
- [ ] 度量 JSON（若做仿制）
- [ ] 图注：n、误差棒定义、面板说明、参考线含义、单次仿真声明
- [ ] 自检：轴/单位、刻度可读、图例不压数据、颜色+线型+标记双编码、字体统一、最终尺寸可读
