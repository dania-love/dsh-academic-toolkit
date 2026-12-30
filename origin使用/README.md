# origin使用 — Origin 2026 学术绘图插件（迁移升级版）

> 2026-12-23 熟练度实验：从 `scripts/paper_figure_origin.py` 迁入并升级为 v2 引擎。
> 本目录只放 Origin 相关的东西：脚本、示例、提示词模板、使用说明。

## 0. 环境要求（作者环境实测于 2026-12-23，供参考）

- **Origin 2026**（自行安装并授权；作者环境验证过），COM ProgID `Origin.ApplicationSI`（也有 `Origin.Application`）。
- **必须用带 pywin32 的 Python**：当前解释器装了 `win32com` 即可；或设环境变量 `WIN32_PY` 指向一个装有 pywin32 的解释器（缺 win32com 时脚本会用 `WIN32_PY` 重执行）。
- 首次 `Dispatch` 若 Origin 未运行会拉起（作者环境约 11 s）；脚本只设 `Visible=0`，**不主动关闭实例**，隐藏进程由使用者自行关闭。
- Origin 运行时会往用户 AppData / Documents\OriginLab 写配置缓存（软件自动行为）。


## 1. 快速用法

```text
python paper_figure_origin.py ^
  --csv data.csv --type line --x step --y loss,acc^
  --xlabel "Training step" --ylabel "Value" --legend "\\l(1) Loss||\\l(2) Accuracy"^
  --outdir out --stem fig_loss --formats pdf,png
```

> 注意：在 bash/命令行里 `--legend` 的值含 `\l(1)` 的反斜杠，Windows 下建议用 `python -c "import sys,runpy; sys.argv=[...]; runpy.run_path(...)"` 或在 Python 里调用，避免 shell 吃反斜杠；也可以不传 `--legend`（多序列自动用列名，实测可出两行图例）。

## 2. 图型（--type → Origin plot code，已实测）

| type | plot code | 说明 |
| --- | --- | --- |
| `line` | 200 | 折线 |
| `scatter` | 201 | 散点 |
| `line_symbol` | 202 | 线+符号 |
| `bar` | 203 | 柱状 |
| `area` | 204 | 面积 |
| `box` | 206 | 箱线 |

## 3. 参数（已实测可用的 LabTalk 子集）

- `--xlabel/--ylabel/--title` → `xb.text$ / yl.text$ / label -s -n gtitle`（中文标签实测可出）。
- `--xlim "0,40" --ylim "0,5"` → `layer.x.from/to`、`layer.y.from/to`（生效）。
- `--logx --logy` → `layer.x.type=2` / `layer.y.type=2`（对数轴生效，实测）。
- `--grid` → `layer.x.grid.show=3; layer.y.grid.show=3;`（实测出主/次网格虚线）。
- `--line-width 1.2` → `set %C -w`。
- `--width-cm / --height-cm`：**未验证成功**——实测 `page.width=12; page.height=10;` 导出的 PNG 只有 6×5 像素（LabTalk 的 page.width/height 单位不是厘米，疑似内部单位/英寸千分之一）。脚本现在不发送这两条命令，只在 meta.warnings 里记录「未应用」，避免静默产出废图。
- `--legend "\\l(1) Loss||\\l(2) Accuracy"`：**`||` 分隔多条**，脚本转成真实 CRLF（见 §6 坑）。不传时多序列自动用 `\\l(i) 列名` 生成图例。
- `--no-legend` 关闭图例。

## 4. 输出

- `<stem>.pdf`、`<stem>.png`（`expGraph type:=pdf|png path:=... filename:=... overwrite:=replace` 导出；只导出 `export_ok` 为 true 的格式）。
- `<stem>.origin.meta.json`：引擎、版本（`@V` 实测 10.30018）、图型、plot code、命令样本、export_ok、failed_cmds、输出存在性。

## 5. 已验证的 Office 交互式路线（原生 GUI 也可用）

Origin 安装根目录顶层实测有 518 个 `.otp/.otpu/.opju` 模板文件（`.otp` 144 / `.otpu` 345 / `.opju` 29；全盘递归含子目录 555 个）。App 目录（C 盘 AppData\Local\OriginLab\Apps）实测 48 个条目（43 个目录 + 5 个文件），含 Correlation Plot、Heat Map with Dendrogram、Design of Experiments、Reliability and Survival Analysis 等。本引擎走 COM+LabTalk 脚本，不依赖 GUI 模板；需要模板版式时可在 GUI 里用这些模板另存，或直接用 `--type` 基础图型。

## 6. 已实测的坑（务必知道）

1. **图例换行**：`legend.text$="\\l(1) A\\n\\l(2) B"` 会把 `\n` 当字面字符，图例只显示成竖排/截断；必须把**真实换行符**放进字符串（LabTalk `legend.text$="\\l(1) A<CR><LF>\\l(2) B"`），实测两行图例正常。脚本用 `||` 转 CRLF 已内置。
2. 列名 `col(2).lname$` 用 Execute 返回 False（未生效）——脚本改用 `legend.text$` 显式给图例名，不依赖 lname。
3. `legend.update()` 实测返回 True，但换行必须靠真实 CRLF，不能靠 `\n`。
4. `col(1)={...}` 只能赋数值数组；NaN 传字符串会失败（当前脚本数据均为有限值）。
5. 脚本只做已实测子集：误差棒、多 Y 轴、多面板、参考线等 LabTalk 语句**未逐项验证**，需要时请在 GUI 或模板里设置（或改用 MATLAB/paper_figure.py）。

## 7. 提示词模板（少提示词出图）

```text
用 Origin 画 <图型>：数据在 <csv>，x=<列>，y=<列>；
轴标题 "<x>" / "<y>"，图例 "<名1>||<名2>"，导出 pdf+png。
```

## 8. 诚实边界

- 本引擎是「数据列 → Origin COM → 模板默认样式 → 导出」的可复现管线；默认导出是 Origin 自带版式（Times、四边框、刻度朝内、红黑色系默认曲线），**未逐项适配期刊版式**。
- 不是 Origin GUI 的全部能力：误差棒/多轴/模板/自定义符号未验证。复杂版式请在 Origin GUI 里用 `.otp` 模板，或改用 MATLAB 引擎。
- 旧路径 `scripts/paper_figure_origin.py` 仍可用（兼容入口，转发到本目录）。

## 9. 进阶实测（2026-12-24，`knowledge/10` 有完整记录）

| 想做的事 | 本机实测结论 |
|---|---|
| 断轴 | `layer.x.breaks.enable=1; layer.x.breaks.count=1; layer.x.break1.from=5; layer.x.break1.to=6;` 全部返回 OK **但导出图不变（diff=0）**；**必须补 `layer.x.breaks.symbol=1;`（可加 `half=5`）** 才会渲染出 `//` 断号与曲线裂口（实测 diff 4266 px） |
| 双 Y 轴 | `layer.y2.showaxes=3` 只显示右轴（标度仍跟左轴）；`layer.y2.type=2` **不是双 Y**（实测把轴变对数混合 1e-10..100，图乱）。同层两曲线默认都走左轴。可行路线：双图层（`layer -n <graph>!layer2;` 实测 `page.nlayers=2`）或 GUI 模板 `DblY.OTP`（未自动化验证） |
| `newbook` | `newbook name:=adv1 options:=2;` FAIL；用 `newbook name:=adv1;` 再 `wks.ncols=3;` |
| 模板保存 | File → 保存模板为 → UserDefined（CSDN 经验，本机未自动化验证） |
| PDF/EPS 字体 | 官方：PDF 选 Fonts Embedded、EPS 选 Use Built-In Fonts；字体扭曲时 `@TO=2` 强制文字转多边形（未实测） |

## 10. 熟练度实验速览（与 MATLAB 侧对应）

- **手工精仿 7 张里 Origin 3 张**：S01（Fig.20 下行业务吞吐）Origin 94.94（ref_clean 690×542）；S02（Trendability）Origin 87.88（ref_clean 全图）；S04（Autoencoder 损失）Origin 74.42（全图，ref 顶部含上一图 229px 残片）。数值见包内 `knowledge/09` §2.1。
- **168 张自动矢量重绘只做 MATLAB**（`MATLAB使用/auto_redraw.py`）：Origin 侧没有对应的自动几何反演管线（LabTalk 子集只覆盖已验证的 6 种图型 + 轴/图例/网格），168 张统计（v45：中位 94.80、≥95 74 张）属于 MATLAB 结果，**不要当成 Origin 的能力**。
- 选哪一侧的判据见 `knowledge/08` §4 与 `origin-matlab-figure-craft` SKILL §1：精确校准/多面板/热图箱线直方 → MATLAB；Origin 工程文件/模板版式 → Origin（GUI）。
- Origin 侧本机实测的进阶坑（断轴必须 `layer.x.breaks.symbol=1`、`layer.y2.type=2` 不是双 Y、`newbook options:=2` FAIL）见本节上方 §9 与 `knowledge/10`。

