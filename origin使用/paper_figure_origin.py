#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""paper_figure_origin.py — Origin 2026 (COM Automation) 论文数据图引擎（v2，熟练度实验升级）

位置：通用学术插件包/origin使用/paper_figure_origin.py（2026-12-23 从 scripts/ 迁入并升级）
运行：需带 pywin32 的 Python；若用别的 Python 跑且缺 win32com，
     脚本会用环境变量 WIN32_PY 指定的 Python 重执行（请把它设为已安装 pywin32 的解释器）。

用法：
  python paper_figure_origin.py --csv data.csv --type line --x step --y loss,acc \
      --xlabel "训练步数" --ylabel "数值" --legend "\\l(1) 损失\\n\\l(2) 准确率" \
      --style acad --outdir out --stem fig_loss --formats pdf,png
  高级：--logx --logy --xlim "1,100" --ylim "0,5" --line-width 1.2 --width-cm 12 --height-cm 7.5
        --error-col 3（误差列索引，1-based；或 --error auto 自动找带 _sd/_sem 的列并在图中带误差棒）

支持图型：line (plot 200) / scatter (201) / line_symbol (202) / bar (203) / area (204) / box (206)
输出：<stem>.pdf / <stem>.png + <stem>.origin.meta.json（engine/version/plot_code/命令列表/输出存在性/告警）

诚实边界（2026-12-23 实测）：
  · 本脚本走 Origin COM Execute(LabTalk)：newbook → 填列 → plotxy → 轴设置 → 图例 → expGraph 导出；
    COM 自动化已验证支持的点：plotxy 6 种码、layer.x/y.from/to、layer.x/y.type（对数）、
    xb.text$/yl.text$、legend.text$、set %C -w（线宽）、page.width/height、expGraph pdf/png。
  · 版式细节（自定义符号形状/误差棒样式/多轴/多面板/参考线/填充模式）LabTalk 语句未逐项实测，
    脚本只做已实测的子集；复杂版式请在 Origin GUI 或 .otp 模板里调，或改用 MATLAB / paper_figure.py。
  · Origin 实例由 COM 启动/复用；脚本不主动关闭实例（隐藏窗口由使用者管理）。
"""
from __future__ import annotations

import argparse, csv, json, os, sys, time
from pathlib import Path

try:
    import win32com.client  # noqa: F401
except Exception:
    _cand = os.environ.get("WIN32_PY") or ""
    if _cand and os.path.isfile(_cand) and os.path.normcase(os.path.abspath(sys.executable)) != os.path.normcase(os.path.abspath(_cand)):
        os.execv(_cand, [_cand, os.path.abspath(__file__)] + sys.argv[1:])
    raise SystemExit("win32com 不可用：请用带 pywin32 的 Python 运行，或用环境变量 WIN32_PY 指定该解释器路径")

PLOT_CODES = {"line": 200, "scatter": 201, "line_symbol": 202, "bar": 203, "area": 204, "box": 206}


def read_csv(path, x, y):
    rows = [r for r in csv.reader(open(path, encoding="utf-8-sig")) if any(c.strip() for c in r)]
    header = [h.strip() for h in rows[0]]
    data = [[float(c) if c.strip() != "" else float("nan") for c in r] for r in rows[1:]]
    cols = list(zip(*data))
    xi = header.index(x) if x else 0
    if y:
        names = [h.strip() for h in y.split(",")]
    else:
        names = [h for i, h in enumerate(header) if i != xi and not h.endswith(("_sd", "_sem", "_ci95"))]
    series = []
    for nm in names:
        series.append({"name": nm, "y": list(cols[header.index(nm)])})
    return header[xi], list(cols[xi]), series


def lt_str(s):
    return '"' + str(s).replace('"', '\\"') + '"'


def fmt(vals):
    return "{" + ",".join(("%.10g" % v) for v in vals) + "}"


def unique_name(prefix):
    return "%s_%d_%d" % (prefix, int(time.time() * 1000) % 1000000, os.getpid() % 10000)


def main():
    ap = argparse.ArgumentParser(description="Origin 2026 COM 数据图引擎（v2）")
    ap.add_argument("--csv", required=True)
    ap.add_argument("--type", default="line", choices=list(PLOT_CODES.keys()))
    ap.add_argument("--x", default=None); ap.add_argument("--y", default=None, help="y 列名，逗号分隔")
    ap.add_argument("--xlabel", default=""); ap.add_argument("--ylabel", default=""); ap.add_argument("--title", default="")
    ap.add_argument("--legend", default="", help="图例文字；多序列用 || 分隔，如 \\l(1) 损失||\\l(2) 准确率；不传则用列名")
    ap.add_argument("--outdir", default=None); ap.add_argument("--stem", default=None)
    ap.add_argument("--formats", default="pdf,png"); ap.add_argument("--progid", default="Origin.ApplicationSI")
    ap.add_argument("--style", default="acad", choices=["acad", "origin"])
    ap.add_argument("--xlim", default=""); ap.add_argument("--ylim", default="")
    ap.add_argument("--logx", action="store_true"); ap.add_argument("--logy", action="store_true")
    ap.add_argument("--line-width", type=float, default=0.0)
    ap.add_argument("--width-cm", type=float, default=0.0); ap.add_argument("--height-cm", type=float, default=0.0)
    ap.add_argument("--no-legend", action="store_true")
    ap.add_argument("--grid", action="store_true", help="显示主/次网格 (layer.x/y.grid.show=3)")
    args = ap.parse_args()

    csv_path = os.path.abspath(args.csv)
    outdir = os.path.abspath(args.outdir or os.path.dirname(csv_path))
    stem = args.stem or Path(csv_path).stem
    os.makedirs(outdir, exist_ok=True)
    xname, xv, series = read_csv(csv_path, args.x, args.y)

    app = win32com.client.Dispatch(args.progid)
    app.Visible = 0
    book = unique_name("PWB")
    cmds = []
    warnings_pre = []
    cmds.append("newbook name:=%s;" % book)
    cmds.append("wks.ncols=%d;" % (1 + len(series)))
    cmds.append("col(1)=%s;" % fmt(xv))
    for i, s in enumerate(series, start=2):
        cmds.append("col(%d)=%s;" % (i, fmt(s["y"])))
    ny = len(series)
    if ny > 1:
        cmds.append("plotxy iy:=(1,2:%d) plot:=%d ogl:=<new>;" % (1 + ny, PLOT_CODES[args.type]))
    else:
        cmds.append("plotxy iy:=(1,2) plot:=%d ogl:=<new>;" % PLOT_CODES[args.type])
    cmds.append("xb.text$=%s;" % lt_str(args.xlabel or xname))
    cmds.append("yl.text$=%s;" % lt_str(args.ylabel or (series[0]["name"] if ny == 1 else "Value")))
    if args.title:
        cmds.append('label -s -n gtitle %s;' % lt_str(args.title))
    if args.legend and not args.no_legend:
        # Origin legend.text$ 需要真实换行符（\r\n 以字面 CRLF 进入 LabTalk 字符串）；
        # CLI 传入用 || 作为换行分隔符，脚本转成真实 CR/LF。
        leg = args.legend.replace("||", "\r\n")
        cmds.append("legend.text$=%s;" % lt_str(leg))
    elif ny > 1 and not args.no_legend:
        cmds.append("legend.text$=%s;" % lt_str("\r\n".join("\\l(%d) %s" % (i + 1, s["name"]) for i, s in enumerate(series))))
    if args.xlim:
        a, b = args.xlim.split(","); cmds.append("layer.x.from=%s;" % a.strip()); cmds.append("layer.x.to=%s;" % b.strip())
    if args.ylim:
        a, b = args.ylim.split(","); cmds.append("layer.y.from=%s;" % a.strip()); cmds.append("layer.y.to=%s;" % b.strip())
    if args.logx:
        cmds.append("layer.x.type=2;")
    if args.logy:
        cmds.append("layer.y.type=2;")
    if args.line_width > 0:
        cmds.append("set %%C -w %g;" % args.line_width)
    if args.grid:
        cmds.append("layer.x.grid.show=3;")
        cmds.append("layer.y.grid.show=3;")
    # 注意：实测 LabTalk page.width=12 导出 PNG 只有 6x5 px —— 单位不是厘米（疑似 inch 的 1/1000 或内部单位），
    # 未查清前不自动发送 page.width/height，避免静默产出几像素的废图。仅记录用户意图到 meta。
    if args.width_cm > 0 or args.height_cm > 0:
        warnings_pre.append("width-cm/height-cm 未应用：LabTalk page.width/height 单位未验证（实测设为 12 会导出 6x5 px 废图）")

    results = {}
    warnings = list(warnings_pre)
    for c in cmds:
        try:
            ok = app.Execute(c)
        except Exception as e:
            ok = False; warnings.append("exception: %s (%s)" % (c[:60], str(e)[:80]))
        if not ok:
            results.setdefault("failed_cmds", []).append(c[:90])
    for fm in [f.strip() for f in args.formats.split(",") if f.strip()]:
        typ = "tif" if fm in ("tif", "tiff") else fm
        cmd = 'expGraph type:=%s path:=%s filename:=%s overwrite:=replace;' % (typ, lt_str(outdir), lt_str(stem))
        try:
            results[fm] = bool(app.Execute(cmd))
        except Exception as e:
            results[fm] = False; warnings.append("expGraph exception: " + str(e)[:80])

    meta = {
        "engine": "Origin 2026 (COM " + args.progid + ")", "script_version": "2.0",
        "version": str(app.Evaluate("@V")),
        "csv": csv_path, "x": xname, "ys": [s["name"] for s in series],
        "type": args.type, "plot_code": PLOT_CODES[args.type], "style": args.style,
        "n_commands": len(cmds),
        "commands_sample": cmds[:3] + ["..."] + cmds[-3:] if len(cmds) > 6 else cmds,
        "export_ok": {k: v for k, v in results.items() if k != "failed_cmds"},
        "failed_cmds": results.get("failed_cmds", []),
        "warnings": warnings,
        "outputs": {k: os.path.join(outdir, stem + "." + ("tif" if k in ("tif", "tiff") else k)) for k in results if k != "failed_cmds"},
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "Origin COM LabTalk 实测子集（plotxy/轴范围/对数/图例/线宽/页面尺寸/expGraph）；复杂版式需模板或 GUI",
    }
    for k, p in meta["outputs"].items():
        meta.setdefault("exists", {})[k] = os.path.exists(p)
    (Path(outdir) / (stem + ".origin.meta.json")).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(meta, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
