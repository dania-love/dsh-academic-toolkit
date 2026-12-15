#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
paper_figure.py — 学术论文规范数据图生成器（matplotlib）。

设计依据（详见 通用学术插件包/specs/figure_rules.json）：
- 实测：145 篇 PDF 快照统计（图注中位 8pt vs 正文 10pt、双栏 raster 图 31.0% 跨栏、
  跨栏宽中位 0.817 / 单栏 0.401 版心宽、图题位置等；口径见 figure_rules.json）
- 规范/指南：Nature figure guide、IEEE Manual/Graphics FAQ、CY/T 171、GB/T 7713.2、PLOS TSRS、UK AF
  （外部核查见 G_feedback_F.md；其中「规范」细分为标准/期刊规范与权威指南，见 figure_rules.json 的 authority_kind）
- 经验：本机 Origin 风格版式（刻度朝内、空心标记、无网格默认）与本地默认参数

venue 预设（lead 裁定的 3 个预设名 zh-journal / ieee-tran / ieee-access，+ none）：
  - zh-journal：中文科技期刊，8pt、单栏 8.0cm / 跨栏 16.0cm、默认 SimSun（宋体）——**本地默认**，非 CY/T/GB 原文
  - ieee-tran：IEEE Transactions/Journals，8pt、单栏 8.89cm(21pc) / 跨栏 18.2cm、默认 Times New Roman
  - ieee-access：**IEEE Access 是双栏**（不是单栏！D 实测 37 篇 Access PDF 全 2-col：page 576×782.93pt、
    栏距 19.7pt、栏宽 241.2pt≈8.51cm、版心约 17.71cm、正文 9.96pt；官方模板未取到）
    → 本脚本预设 single 8.51cm / double 17.71cm，font_pt 8 依图件指导保留（正文 9.96pt 作注释）
  - none：不套预设，8pt、单栏 8.6cm
  - 兼容别名：`ieee` → `ieee-tran`；`nature` → `none`（**不是 lead 三预设之一**，仅参考 Nature figure guide：
    需手动 --font-size 7 --width-cm 8.9 或 18.3）
  **注意**：zh-journal 的 8.0cm/16.0cm/8pt 与 ieee-tran 的 8.89/18.2 都是本地默认或按实测/模板的参考值，
  不是 CY/T 171 或 GB/T 7713.2 原文；具体数值必须按目标刊作者指南覆盖。

用法（PowerShell/CMD 均可，python 用绝对路径）：
  "C:\\Users\\YOUR_NAME\\.dsh\\dsh-runtimes\\dsh-primary-runtime\\dependencies\\python\\python.exe" paper_figure.py ^
      --csv data.csv --type line --x step --y loss,acc --xlabel "训练步数" --ylabel "数值" ^
      --lang zh --venue zh-journal --outdir out --stem fig_loss
  --layout single|double（选 venue 的单栏/跨栏宽度；也可 --width-cm 精确覆盖）

  - CSV 第一行为表头；x 列默认第一列；y 列可多个。
  - 误差棒（--error auto）：CSV 中与 y 同名的列加后缀 `_sd` / `_sem` / `_ci95` / `_err`（对称误差棒半宽，
    y ± 值；`_ci95` 给 95%CI 半宽）；或非对称误差 `_errlo` / `_errhi`（相对 y 的下/上误差量，**不是绝对上下界**，
    对应 matplotlib yerr=[lo,hi]）。**优先级**：若 `_errlo/_errhi` 同时存在 → 用非对称（若同时也有对称列则警告并优先非对称）；
    只给一侧 → 警告并跳过该序列误差棒；meta 会记录 error_mode（symmetric/asymmetric/one_sided_ignored/none）。
    `--error none` 关闭全部误差棒。
  - 输出（--outdir，默认与 CSV 同目录）：按 --formats（默认 `pdf,png`，可加 `eps,svg,tif`）：
    PDF/EPS/SVG（矢量，字体 Type42 嵌入，bbox_inches=None 保持精确物理宽）、
    PNG/TIFF（默认 300 dpi；IEEE 线图/含表可 --dpi 600）、<stem>.csv（实际绘制数据）、
    <stem>.meta.json（source_csv+sha256、实测 PDF 页面尺寸、PNG 像素、series/error_mode/n、来源声明等）。
  - 图型：line / bar / scatter / box（box 为宽表：每列一个分布；matplotlib>=3.9 用 tick_labels，旧版回退 labels）。

设计约定：
- 无上/右边框默认（--spines open），可 --spines box 恢复四边框。
- 默认无网格（Nature 指南避免背景网格线）；--grid on 可开浅色虚线。
- 刻度方向默认朝内（Origin 风格，经验）；--tick-dir out 可改。
- 色盲友好 Okabe-Ito 8 色；每个序列同时用 marker 形状区分（灰度打印可辨）。
- 默认不画图内标题（论文图的标题在图题里）；--title 可加。
- 默认白底、无透明；字体按 --lang/--font：
  英文默认 Times New Roman → fallback TeX Gyre Termes / Liberation Serif / Arial / Liberation Sans / DejaVu Sans；
  中文默认 SimSun → fallback FandolSong → Noto Serif SC → SimHei → Microsoft YaHei → DejaVu Sans。
  meta 记录 font_requested / font_fallback / fallback_from；跨机/CI 可自动落到 TeX Live 的 Fandol/TeX Gyre 或系统 Noto。
- **尺寸契约**：savefig 用 bbox_inches=None（不 tight 裁切），PDF 页面尺寸=配置的 width_cm × height_cm；
  meta 里同时记录实测 PDF 页面尺寸，便于核对。
- 来源/AI 披露（可选，不阻塞生成）：--source-type self_data|self_drawn|adapted|reprinted（默认 self_data）；
  adapted/reprinted 建议给 --license-ref 或 --permission-ref + --original-ref（缺失仅警告）；ai_assisted/ai_generated
  用于数据图按政策拒绝（数据图须由真实数据经脚本生成）。所有声明为作者声明（meta.source.asserted_by），非机器验证。
- pydeps 路径可用环境变量 PAPER_FIGURE_PYDEPS 覆盖（默认 D:\\dsh-local\\tools\\pydeps）。
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from pathlib import Path

# ---- 让系统 python 也能 import 到 D 盘 pydeps 里的 matplotlib/numpy ----
_PYDEPS = os.environ.get("PAPER_FIGURE_PYDEPS", r"D:\dsh-local\tools\pydeps")
if os.path.isdir(_PYDEPS) and _PYDEPS not in sys.path:
    sys.path.insert(0, _PYDEPS)
# 额外允许调用者已设置的 PYTHONPATH 生效（不再重复插入）

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager as fm  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402

# Okabe-Ito 色盲友好 8 色（Wong 2011; Nature figure guide 推荐）
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#CC79A7",
           "#56B4E9", "#D55E00", "#F0E442", "#000000"]
MARKERS = ["o", "s", "^", "D", "v", "p", "*", "X"]
ERR_SUFFIXES = [("_sd", "SD"), ("_sem", "SEM"), ("_ci95", "95% CI"), ("_err", "error")]

# 版面预设：lead 裁定的 3 个预设（zh-journal / ieee-tran / ieee-access）+ none。
# 宽度/字号为本地默认或按实测/模板的参考值，不是 CY/T/GB 原文；
# ieee-access 是**双栏**（D 实测 37 篇 Access PDF：全 2-col，576×782.93pt，栏距 19.7pt，
# 栏宽 241.2pt≈8.51cm，版心≈17.71cm，正文 9.96pt；官方模板未取到）。
VENUE = {
    "zh-journal": {"font_pt": 8.0, "single_cm": 8.0, "double_cm": 16.0, "tick_pt": 7.0},
    "ieee-tran": {"font_pt": 8.0, "single_cm": 8.89, "double_cm": 18.2, "tick_pt": 7.0},
    "ieee-access": {"font_pt": 8.0, "single_cm": 8.51, "double_cm": 17.71, "tick_pt": 7.0},
    "none": {"font_pt": 8.0, "single_cm": 8.6, "double_cm": 17.0, "tick_pt": 7.0},
}
VENUE_ALIASES = {"ieee": "ieee-tran", "nature": "none"}


def has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" for ch in (text or ""))


def _register_fallback_fonts():
    """把 TeX Live 的 Fandol/TeX Gyre 等开源字体文件注册进 matplotlib（找不到就跳过）。"""
    cands = [
        r"D:\texlive\2026\texmf-dist\fonts\opentype\public\fandol\FandolSong-Regular.otf",
        r"D:\texlive\2026\texmf-dist\fonts\opentype\public\fandol\FandolHei-Regular.otf",
        r"D:\texlive\2026\texmf-dist\fonts\opentype\public\tex-gyre\texgyretermes-regular.otf",
        r"D:\texlive\2026\texmf-dist\fonts\opentype\public\tex-gyre\texgyreheros-regular.otf",
        r"C:\Windows\Fonts\NotoSerifSC-VF.ttf",
        r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    ]
    for p in cands:
        if os.path.isfile(p):
            try:
                fm.fontManager.addfont(p)
            except Exception:
                pass


def pick_font(lang: str, override: str | None = None):
    """返回 (used_font, requested_font, fallback_bool)。含开源 fallback 链（G #20）。"""
    _register_fallback_fonts()
    names = {f.name for f in fm.fontManager.ttflist}
    if lang == "zh":
        default_chain = ["SimSun", "宋体", "FandolSong", "Noto Serif SC", "SimHei", "FandolHei",
                         "Noto Sans SC", "Microsoft YaHei", "DejaVu Sans"]
        default_req = "SimSun"
    else:
        default_chain = ["Times New Roman", "TeX Gyre Termes", "Liberation Serif", "Arial",
                         "Liberation Sans", "Helvetica", "DejaVu Sans"]
        default_req = "Times New Roman"
    if override:
        requested = override
        cands = [override] + [c for c in default_chain if c != override]
    else:
        requested = default_req
        cands = default_chain
    for c in cands:
        if c in names:
            return c, requested, (c != requested)
    return "DejaVu Sans", requested, True


def resolve_err(cols, y, error_mode):
    """返回误差解析：mode=symmetric/asymmetric/one_sided_ignored/none；cols；label；lo/hi 列名。"""
    if error_mode == "none":
        return {"mode": "none", "cols": [], "label": None}
    has_sym = [(y + suf, label) for suf, label in ERR_SUFFIXES if (y + suf) in cols]
    lo, hi = y + "_errlo", y + "_errhi"
    has_lo, has_hi = lo in cols, hi in cols
    if has_lo or has_hi:
        if not (has_lo and has_hi):
            missing = "errhi" if has_lo else "errlo"
            print(f"WARNING: {y} 只给了一侧非对称误差（缺 {y}_{missing}），跳过该序列误差棒", file=sys.stderr)
            return {"mode": "one_sided_ignored", "cols": [lo] if has_lo else [hi], "label": "asymmetric incomplete"}
        if has_sym:
            print(f"WARNING: {y} 同时存在对称与 _errlo/_errhi 误差列，优先使用非对称", file=sys.stderr)
        return {"mode": "asymmetric", "cols": [lo, hi], "label": "asymmetric (lower/upper error magnitude)",
                "lo": lo, "hi": hi}
    if has_sym:
        return {"mode": "symmetric", "cols": [has_sym[0][0]], "label": has_sym[0][1]}
    return {"mode": "none", "cols": [], "label": None}


def read_csv(path: str):
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit("CSV 为空: " + path)
    cols = list(rows[0].keys())
    data = {}
    for c in cols:
        data[c] = [r.get(c, "") for r in rows]
    return cols, data


def to_float_list(vals):
    out = []
    for v in vals:
        s = str(v).strip()
        if s == "":
            out.append(np.nan)
        elif s.lower() in ("na", "nan", "null", "none"):
            out.append(np.nan)
        else:
            out.append(float(s))
    return np.asarray(out, dtype=float)


def build_yerr(raw, res):
    """按 resolve_err 的结果构造 yerr：对称 → 1D 半宽；非对称 → 2×N（下/上误差量）。"""
    if res["mode"] == "symmetric":
        return to_float_list(raw[res["cols"][0]])
    if res["mode"] == "asymmetric":
        lo = to_float_list(raw[res["lo"]])
        hi = to_float_list(raw[res["hi"]])
        return np.vstack([lo, hi])
    return None


def apply_rc(font_name, font_pt, tick_pt):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [font_name, "DejaVu Sans"],
        "font.size": float(font_pt),
        "axes.labelsize": float(font_pt),
        "axes.titlesize": float(font_pt),
        "xtick.labelsize": float(tick_pt),
        "ytick.labelsize": float(tick_pt),
        "legend.fontsize": float(tick_pt),
        "axes.unicode_minus": False,
        "pdf.fonttype": 42,   # TrueType 嵌入，文字可编辑/可提取（Nature 要求）
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "axes.linewidth": 0.8,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.width": 0.8,
        "ytick.major.width": 0.8,
        "xtick.minor.visible": False,
        "ytick.minor.visible": False,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        # 不使用 tight bbox：保持配置的物理宽度（PDF 页面 = figsize），tight_layout 已在保存前调用
        "savefig.bbox": None,
        "savefig.pad_inches": 0.0,
    })


def style_axes(ax, args):
    if args.spines == "open":
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    for sp in ax.spines.values():
        sp.set_linewidth(0.8)
    ax.tick_params(direction=args.tick_dir, length=3.2, width=0.8, pad=2.5)
    if args.grid == "on":
        ax.grid(True, which="major", linestyle="--", linewidth=0.4, color="0.75", alpha=0.8)
        ax.set_axisbelow(True)
    else:
        ax.grid(False)
    if args.logx:
        ax.set_xscale("log")
        ax.xaxis.set_minor_locator(NullLocator())
    if args.logy:
        ax.set_yscale("log")
        ax.yaxis.set_minor_locator(NullLocator())
    if args.xlim:
        a, b = [float(v) for v in args.xlim.split(",")]
        ax.set_xlim(a, b)
    if args.ylim:
        a, b = [float(v) for v in args.ylim.split(",")]
        ax.set_ylim(a, b)


def measure_outputs(pdf_path, png_path=None, tif_path=None):
    """实测 PDF 页面尺寸与 PNG/TIFF 像素，写进 meta 以便核对（失败不致命）。"""
    m = {}
    if pdf_path is not None:
        try:
            _lib = r"E:\academic-corpus\安装的东西\pylibs"
            if os.path.isdir(_lib) and _lib not in sys.path:
                sys.path.insert(0, _lib)
            from pypdf import PdfReader
            b = PdfReader(str(pdf_path)).pages[0].mediabox
            w, h = float(b.width), float(b.height)
            m["pdf_page_pt"] = [round(w, 2), round(h, 2)]
            m["pdf_page_cm"] = [round(w / 72.0 * 2.54, 3), round(h / 72.0 * 2.54, 3)]
        except Exception as e:  # pragma: no cover
            m["pdf_measure_error"] = str(e)
    try:
        from PIL import Image
        for key, p in (("png_px", png_path), ("tif_px", tif_path)):
            if p is not None:
                im = Image.open(str(p))
                m[key] = [im.width, im.height]
    except Exception as e:  # pragma: no cover
        m["image_measure_error"] = str(e)
    return m


def save_outputs(fig, args, outdir: Path, meta: dict):
    outdir.mkdir(parents=True, exist_ok=True)
    base = outdir / args.stem
    meta_path = base.with_suffix(".meta.json")
    fmt_list = [f.strip().lower() for f in args.formats.split(",") if f.strip()]
    outputs = {}
    for fmt in fmt_list:
        if fmt == "png":
            p = base.with_suffix(".png")
            fig.savefig(p, dpi=args.dpi, bbox_inches=None)
        elif fmt in ("tif", "tiff"):
            p = base.with_suffix(".tif" if fmt == "tif" else ".tiff")
            fig.savefig(p, dpi=args.dpi, bbox_inches=None)
        else:
            p = base.with_suffix("." + fmt)
            fig.savefig(p, bbox_inches=None)
        outputs[fmt] = str(p)
    plt.close(fig)
    meta["bbox_inches"] = "none"
    meta["formats"] = fmt_list
    meta["measurements"] = measure_outputs(
        outputs.get("pdf"), outputs.get("png"), outputs.get("tif") or outputs.get("tiff"))
    pxinfo = meta.get("measurements", {}).get("png_px") or meta.get("measurements", {}).get("tif_px")
    if pxinfo and meta.get("width_cm"):
        meta["measurements"]["raster_effective_dpi_x"] = round(pxinfo[0] / (meta["width_cm"] / 2.54), 1)
    meta["outputs"] = outputs
    meta["outputs"]["meta"] = str(meta_path)
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    return meta["outputs"]


def write_used_csv(outdir: Path, stem: str, cols_used, data_used, input_csv: str):
    """把实际绘制的列导出为 <stem>.csv（与输入同目录同名时跳过覆盖）。"""
    out_csv = outdir / (stem + ".csv")
    try:
        same = Path(input_csv).resolve() == out_csv.resolve()
    except Exception:
        same = False
    if not same:
        with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols_used)
            n = len(data_used[cols_used[0]])
            for i in range(n):
                w.writerow([data_used[c][i] for c in cols_used])
    return str(out_csv)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Publication-style figure from CSV (matplotlib).")
    ap.add_argument("--csv", required=True, help="输入 CSV 路径（首行表头）")
    ap.add_argument("--type", default="line", choices=["line", "bar", "scatter", "box"], help="图型")
    ap.add_argument("--x", default=None, help="x 列名（默认第一列；box 用不到）")
    ap.add_argument("--y", default=None, help="y 列名，逗号分隔（可多个）；默认所有数值列（排除 _sd/_sem/_ci95/_err/_errlo/_errhi）")
    ap.add_argument("--error", default="auto", choices=["auto", "none"],
                    help="误差棒：auto=自动用 <y>_sd/_sem/_ci95/_err（对称半宽）或 <y>_errlo/_errhi（相对 y 的下/上误差量，非绝对界）；"
                         "只给一侧→警告并跳过；同时有对称与非对称→优先非对称")
    ap.add_argument("--lang", default="auto", choices=["auto", "zh", "en"], help="图内语言（决定默认字体）")
    ap.add_argument("--font", default=None, help="强制字体名（如 'Times New Roman' / 'SimSun'）")
    ap.add_argument("--venue", default="none", choices=["none", "zh-journal", "ieee-tran", "ieee-access", "ieee", "nature"],
                    help="版面预设：zh-journal / ieee-tran / ieee-access（lead 裁定 3 个）+ none；"
                         "ieee-access 是双栏（实测 8.51/17.71cm，非单栏）；ieee→ieee-tran 别名；"
                         "nature 非三预设、仅参考（映射 none，需自行 --font-size 7 --width-cm 8.9/18.3）。"
                         "zh-journal 8.0/16.0cm/8pt 为本地默认，按目标刊覆盖")
    ap.add_argument("--layout", default="single", choices=["single", "double"],
                    help="宽度档：single=venue 单栏宽；double=venue 跨栏宽（zh-journal 16.0 / ieee-tran 18.2 / ieee-access 17.71cm）")
    ap.add_argument("--formats", default="pdf,png", help="输出格式逗号列表，可选 pdf,png,eps,svg,tif/tiff（默认 pdf,png；主图建议矢量）")
    ap.add_argument("--font-size", type=float, default=None, help="图内文字字号 pt（默认按 venue：8/7/8/8）")
    ap.add_argument("--width-cm", type=float, default=None, help="图宽 cm（默认按 venue 的 single：zh-journal 8.0 / ieee-tran 8.89 / ieee-access 8.51 / none 8.6）")
    ap.add_argument("--height-cm", type=float, default=6.0, help="图高 cm（默认 6.0）")
    ap.add_argument("--dpi", type=int, default=300, help="PNG/位图 dpi（默认 300；IEEE 线图可 600）")
    ap.add_argument("--spines", default="open", choices=["open", "box"], help="边框：open=无上/右，box=四边")
    ap.add_argument("--grid", default="off", choices=["off", "on"], help="背景网格（默认 off）")
    ap.add_argument("--tick-dir", default="in", choices=["in", "out"], help="刻度朝向（默认 in）")
    ap.add_argument("--logx", action="store_true", help="x 对数轴（仅 10^n 主刻度并关闭次刻度）")
    ap.add_argument("--logy", action="store_true", help="y 对数轴（同上）")
    ap.add_argument("--xlabel", default="", help="x 轴标签（含单位，如 '时间 / s'）")
    ap.add_argument("--ylabel", default="", help="y 轴标签（含单位，如 '响应 / V'）")
    ap.add_argument("--title", default="", help="图内标题（论文图默认不写；建议写在图题）")
    ap.add_argument("--legend", default="auto", choices=["auto", "on", "off"], help="图例（auto=多序列才显示）")
    ap.add_argument("--legend-loc", default="best", help="图例位置（best/upper left/...）")
    ap.add_argument("--markers", default="auto", choices=["auto", "on", "off"], help="line 图是否用 marker（auto=on）")
    ap.add_argument("--rotate-xtick", type=float, default=0.0, help="x 刻度标签旋转角度（bar 类别长时用，如 30）")
    ap.add_argument("--xlim", default=None, help="x 范围 'min,max'")
    ap.add_argument("--ylim", default=None, help="y 范围 'min,max'")
    ap.add_argument("--outdir", default=None, help="输出目录（默认与 CSV 同目录）")
    ap.add_argument("--stem", default=None, help="输出文件名主干（默认 CSV 文件名主干）")
    ap.add_argument("--source-type", default="self_data", choices=["self_data", "self_drawn", "adapted", "reprinted", "ai_assisted", "ai_generated"],
                    help="来源声明（可选，不阻塞）：数据图默认 self_data；adapted/reprinted 建议给 license/permission/original ref；"
                         "ai_assisted/ai_generated 对数据图按政策拒绝")
    ap.add_argument("--license-ref", default=None, help="许可引用（如 CC BY 4.0 / 许可证号）")
    ap.add_argument("--permission-ref", default=None, help="授权/permission letter 引用号")
    ap.add_argument("--original-ref", default=None, help="原图文献引用（如 [12] 或 DOI）")
    ap.add_argument("--ai-disclosure", default=None, help="AI 使用披露文本（仅目标刊允许场景；数据图生成不用）")
    ap.add_argument("--asserted-by", default="author", help="声明人（默认 author）；值为作者声明、非机器验证")
    args = ap.parse_args(argv)

    csv_path = str(Path(args.csv).resolve())
    cols, raw = read_csv(csv_path)
    if args.x is None:
        args.x = cols[0]
    if args.x not in cols:
        raise SystemExit(f"x 列 {args.x!r} 不在 CSV 列里: {cols}")
    if args.y is None:
        err_like = tuple(s for s, _ in ERR_SUFFIXES) + ("_errlo", "_errhi")
        ys = [c for c in cols if c != args.x and not c.endswith(err_like)]
    else:
        ys = [s.strip() for s in args.y.split(",") if s.strip()]
    if not ys:
        raise SystemExit("没有可绘制的 y 列")
    for y in ys:
        if y not in cols:
            raise SystemExit(f"y 列 {y!r} 不在 CSV 列里: {cols}")

    outdir = Path(args.outdir).resolve() if args.outdir else Path(csv_path).parent
    if args.stem is None:
        args.stem = Path(csv_path).stem

    # 语言检测：标签/ytick/categories 含中文即判 zh
    probe = " ".join([args.xlabel, args.ylabel, args.title, " ".join(ys)])
    if args.type == "bar":
        probe += " " + " ".join(str(v) for v in raw.get(args.x, [])[:50])
    lang = args.lang if args.lang != "auto" else ("zh" if has_cjk(probe) else "en")
    argv_venue = args.venue
    if args.venue in VENUE_ALIASES:
        args.venue = VENUE_ALIASES[args.venue]
    v = VENUE[args.venue]
    font_pt = args.font_size if args.font_size is not None else v["font_pt"]
    tick_pt = max(5.0, font_pt - 1.0)
    width_cm = args.width_cm if args.width_cm is not None else v["double_cm" if args.layout == "double" else "single_cm"]
    font_name, font_requested, font_fallback = pick_font(lang, args.font)
    apply_rc(font_name, font_pt, tick_pt)

    # 来源/AI 披露声明（可选，不阻塞；见 G #23）
    if args.source_type in ("ai_assisted", "ai_generated"):
        raise SystemExit("拒绝：数据图必须由真实数据经脚本生成（self_data/self_drawn）；"
                         "ai_assisted/ai_generated 不得用于数据图/原始研究图（见 figure_rules.json ai 政策）。")
    src = {
        "type": args.source_type,
        "license_ref": args.license_ref,
        "permission_ref": args.permission_ref,
        "original_ref": args.original_ref,
        "ai_disclosure": args.ai_disclosure,
        "asserted_by": args.asserted_by,
        "assertion_note": "author-declared, not machine verified",
    }
    if args.source_type in ("adapted", "reprinted"):
        if not (args.license_ref or args.permission_ref):
            print(f"WARNING: source_type={args.source_type} 但未给 --license-ref/--permission-ref；"
                  "复用/改编受版权保护图需许可并写 credit line（非阻塞，仅警告）", file=sys.stderr)
        if not args.original_ref:
            print(f"WARNING: source_type={args.source_type} 但未给 --original-ref", file=sys.stderr)
        if args.original_ref:
            verb = "Reprinted" if args.source_type == "reprinted" else "Adapted"
            if args.permission_ref or args.license_ref:
                src["credit_line"] = f"{verb} with permission from {args.original_ref}"
            else:
                src["credit_line"] = f"{verb} from {args.original_ref}"

    fig, ax = plt.subplots(figsize=(width_cm / 2.54, args.height_cm / 2.54))
    meta = {
        "schema": "paper-figure-meta/v1",
        "generator": "paper_figure.py",
        "type": args.type, "lang": lang, "venue": args.venue, "venue_requested": argv_venue,
        "layout": args.layout,
        "font": font_name, "font_requested": font_requested, "font_fallback": bool(font_fallback),
        "fallback_from": font_requested if font_fallback else None,
        "font_pt": font_pt, "tick_pt": tick_pt,
        "width_cm": width_cm, "height_cm": args.height_cm, "dpi": args.dpi,
        "source_csv": csv_path,
        "source_csv_sha256": hashlib.sha256(open(csv_path, "rb").read()).hexdigest(),
        "x": args.x, "y": ys,
        "labels": {"x": args.xlabel, "y": args.ylabel, "title": args.title},
        "source": src,
        "style": {"spines": args.spines, "grid": args.grid, "tick_dir": args.tick_dir,
                  "palette": PALETTE, "markers": MARKERS, "error": args.error,
                  "error_bar_semantics": "symmetric: ± <y>_sd/_sem/_ci95/_err half-width; "
                                         "asymmetric: <y>_errlo/_errhi = lower/upper error magnitude relative to y (not absolute bounds)"},
        "series": [],
    }
    cols_used = [args.x]
    data_used = {args.x: raw[args.x]}
    nrows = len(raw[args.x])

    if args.type in ("line", "scatter", "bar"):
        xnum = None
        if args.type in ("line", "scatter"):
            xnum = to_float_list(raw[args.x])
            if np.isnan(xnum).any():
                raise SystemExit(f"{args.type} 要求 x 列 {args.x!r} 为数值（bar 可用类别字符串）")
        multi = len(ys) > 1
        if args.type == "bar":
            positions = np.arange(nrows, dtype=float)
            k = len(ys)
            width = 0.8 / max(1, k)
            for si, y in enumerate(ys):
                val = to_float_list(raw[y])
                res = resolve_err(cols, y, args.error)
                for c in res["cols"]:
                    if c in cols:
                        cols_used.append(c)
                        data_used[c] = raw[c]
                err = build_yerr(raw, res)
                data_used[y] = raw[y]
                cols_used.append(y)
                offset = (si - (k - 1) / 2.0) * width
                kw = dict(color=PALETTE[si % len(PALETTE)], width=width * 0.88,
                          label=y, edgecolor="black", linewidth=0.5)
                if err is not None:
                    ax.bar(positions + offset, val, yerr=err, capsize=3,
                           error_kw=dict(elinewidth=0.8, capthick=0.8, ecolor="black"), **kw)
                else:
                    ax.bar(positions + offset, val, **kw)
                meta["series"].append({"name": y, "n": int(nrows), "error_mode": res["mode"],
                                       "error_cols": res["cols"], "error_type": res["label"]})
            ax.set_xticks(positions)
            ax.set_xticklabels([str(vv) for vv in raw[args.x]], rotation=args.rotate_xtick,
                               ha="right" if args.rotate_xtick else "center")
            ax.set_xlim(-0.6, nrows - 0.4)
        else:
            use_marker = (args.markers != "off")
            for si, y in enumerate(ys):
                val = to_float_list(raw[y])
                res = resolve_err(cols, y, args.error)
                for c in res["cols"]:
                    if c in cols:
                        cols_used.append(c)
                        data_used[c] = raw[c]
                err = build_yerr(raw, res)
                data_used[y] = raw[y]
                cols_used.append(y)
                color = PALETTE[si % len(PALETTE)]
                marker = MARKERS[si % len(MARKERS)] if (use_marker or args.type == "scatter") else None
                if args.type == "line":
                    if err is not None:
                        ax.errorbar(xnum, val, yerr=err, color=color, marker=marker,
                                    markersize=4 if marker else 0, markerfacecolor="white",
                                    markeredgecolor=color, markeredgewidth=0.9, linewidth=1.2,
                                    capsize=3, elinewidth=0.8, capthick=0.8, label=y)
                    else:
                        ax.plot(xnum, val, color=color, marker=marker,
                                markersize=4 if marker else 0, markerfacecolor="white",
                                markeredgecolor=color, markeredgewidth=0.9, linewidth=1.2, label=y)
                else:  # scatter
                    if err is not None:
                        ax.errorbar(xnum, val, yerr=err, fmt=marker or "o", color=color,
                                    markersize=4.5, markerfacecolor="white", markeredgecolor=color,
                                    markeredgewidth=0.9, capsize=3, elinewidth=0.8,
                                    capthick=0.8, label=y, linestyle="none")
                    else:
                        ax.scatter(xnum, val, color=color, marker=marker or "o", s=16,
                                   facecolors="white", edgecolors=color, linewidths=0.9, label=y)
                meta["series"].append({"name": y, "n": int(np.sum(~np.isnan(val))),
                                       "error_mode": res["mode"], "error_cols": res["cols"],
                                       "error_type": res["label"]})
    elif args.type == "box":
        cols_used = []
        data = []
        labels = []
        for y in ys:
            val = to_float_list(raw[y])
            val = val[~np.isnan(val)]
            data.append(val)
            labels.append(y)
            cols_used.append(y)
            data_used[y] = raw[y]
            meta["series"].append({"name": y, "n": int(len(val)), "error_mode": "none",
                                   "error_cols": [], "error_type": None})
        box_kw = dict(widths=0.5, patch_artist=True, showfliers=True,
                      medianprops=dict(color="black", linewidth=1.0),
                      whiskerprops=dict(linewidth=0.8), capprops=dict(linewidth=0.8),
                      flierprops=dict(marker="o", markersize=2.5, markerfacecolor="white",
                                      markeredgecolor="0.35", markeredgewidth=0.6))
        try:
            bp = ax.boxplot(data, tick_labels=labels, **box_kw)  # matplotlib >= 3.9
        except TypeError:
            bp = ax.boxplot(data, labels=labels, **box_kw)       # 旧版本回退
        for i, patch in enumerate(bp["boxes"]):
            c = PALETTE[i % len(PALETTE)]
            patch.set_facecolor(c)
            patch.set_alpha(0.28)
            patch.set_edgecolor("black")
            patch.set_linewidth(0.7)

    style_axes(ax, args)
    if args.xlabel:
        ax.set_xlabel(args.xlabel)
    if args.ylabel:
        ax.set_ylabel(args.ylabel)
    if args.title:
        ax.set_title(args.title)
    if args.rotate_xtick and args.type != "bar":
        plt.setp(ax.get_xticklabels(), rotation=args.rotate_xtick,
                 ha="right" if args.rotate_xtick else "center")
    show_legend = (args.legend == "on") or (args.legend == "auto" and len(ys) > 1)
    if show_legend and args.type != "box":
        ax.legend(loc=args.legend_loc, handlelength=2.2, borderaxespad=0.3)
    fig.tight_layout(pad=0.3)

    meta["rows"] = int(nrows)
    outdir.mkdir(parents=True, exist_ok=True)
    # 写实际数据 CSV（先写，再写图）
    if args.type == "box":
        cols_used = ys
    used_csv = write_used_csv(outdir, args.stem, cols_used, data_used, csv_path)
    outs = save_outputs(fig, args, outdir, meta)
    meta["outputs"]["csv"] = used_csv
    with open(meta["outputs"]["meta"], "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps({"ok": True, "type": args.type, "lang": lang, "font": font_name,
                      "font_fallback": bool(font_fallback), "fallback_from": font_requested if font_fallback else None,
                      "series": len(ys), "rows": int(nrows),
                      "outputs": {**outs, "csv": used_csv}},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
